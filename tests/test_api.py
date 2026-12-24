import os
import tempfile
import unittest
from unittest.mock import patch
import fitz
from fastapi.testclient import TestClient
from eduhelper.main import app
from eduhelper import learning, llm, curriculum

class EduHelperTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory()
        self.env=patch.dict(os.environ,{"EDUHELPER_DB":self.temp.name+"/test.db","LLM_API_KEY":"","TAVILY_API_KEY":"","EMBEDDING_MODEL":""})
        self.env.start()
        self.client=TestClient(app)
        self.client.__enter__()
        response=self.client.post("/api/auth/register",json={"name":"Student One","email":"one@example.test","password":"example-test-password"})
        self.assertEqual(response.status_code,201,response.text)
        response=self.client.post("/api/subjects",json={"name":"Data Structures and Algorithms"})
        self.assertEqual(response.status_code,201)
        self.sid=response.json()["id"]
        self.base="/api/subjects/"+self.sid

    def other_student(self):
        other=TestClient(app)
        response=other.post("/api/auth/register",json={"name":"Student Two","email":"two@example.test","password":"other-test-password"})
        self.assertEqual(response.status_code,201,response.text)
        return other

    def tearDown(self):
        self.client.__exit__(None,None,None)
        self.env.stop()
        self.temp.cleanup()

    def test_diagnostic_roadmap_tracking_and_isolation(self):
        response=self.client.post(self.base+"/quizzes",json={"count":20})
        self.assertEqual(response.status_code,200,response.text)
        quiz=response.json()
        self.assertEqual(len(quiz["questions"]),20)
        self.assertNotIn("answer",quiz["questions"][0])
        self.assertNotIn("explanation",quiz["questions"][0])
        r=self.client.post(self.base+"/quizzes/"+quiz["id"]+"/submit",json={"answers":[0]*20})
        self.assertEqual(r.status_code,200,r.text)
        result=r.json()
        self.assertEqual(result["total"],20)
        self.assertEqual(sum(x["total"] for x in result["breakdown"]),20)
        self.assertEqual(self.client.post(self.base+"/quizzes/"+quiz["id"]+"/submit",json={"answers":[0]*20}).status_code,409)
        plan=self.client.post(self.base+"/roadmap/preview",json={}).json()["topics"]
        self.assertGreaterEqual(len(plan),5)
        self.assertEqual(self.client.put(self.base+"/roadmap",json={"topics":plan}).status_code,200)
        detail=self.client.get(self.base).json()
        self.assertEqual(len(detail["attempts"]),1)
        t=detail["topics"][0]
        self.assertEqual(t["completed"],0)
        self.assertIsNotNone(t["mastery"])
        self.assertEqual(self.client.patch(self.base+"/topics/"+t["id"],json={"completed":True}).json()["completed"],1)
        # Regenerating the same plan preserves manual progress.
        self.client.put(self.base+"/roadmap",json={"topics":plan})
        self.assertEqual(self.client.get(self.base).json()["topics"][0]["completed"],1)
        # Different browser session cannot access this subject.
        other=self.other_student()
        self.assertEqual(other.get(self.base).status_code,404)
        self.assertEqual(other.get("/api/subjects").json(),[])
        self.assertEqual(self.client.patch(self.base+"/topics/"+t["id"],headers={"origin":"https://example.com"},json={"completed":False}).status_code,403)

    def test_pdf_rag_citations_and_unrelated_query(self):
        document=fitz.open()
        p=document.new_page();p.insert_text((72,72),"Binary search halves the sorted search interval.")
        p=document.new_page();p.insert_text((72,72),"BFS uses a queue to visit graph vertices layer by layer.")
        pdf=document.tobytes()
        document.close()
        r=self.client.post(self.base+"/documents",files={"file":("lecture.pdf",pdf,"application/pdf")})
        self.assertEqual(r.status_code,200,r.text)
        did=r.json()["id"]
        result=self.client.post(self.base+"/documents/action",json={"document_id":did,"task":"answer","focus":"BFS queue"}).json()
        self.assertIn("queue",result["answer"])
        self.assertEqual(result["sources"][0]["page"],2)
        unrelated=self.client.post(self.base+"/documents/action",json={"document_id":did,"task":"answer","focus":"photosynthesis chlorophyll"}).json()
        self.assertEqual(unrelated["sources"],[])
        tutor=self.client.post(self.base+"/tutor",json={"message":"BFS queue","document_id":did}).json()
        self.assertEqual(tutor["tools"],["retrieve_documents"])
        self.assertEqual(tutor["sources"][0]["page"],2)
        self.assertEqual(len(self.client.get(self.base).json()["messages"]),2)
        other=self.other_student()
        self.assertEqual(other.get(self.base).status_code,404)

    def test_offline_mode_and_resources(self):
        r=self.client.get(self.base+"/resources")
        self.assertEqual(r.json()["mode"],"curated")
        self.assertTrue(r.json()["items"])
        r=self.client.post("/api/subjects",json={"name":"Digital Signal Processing"})
        sid=r.json()["id"]
        self.assertEqual(self.client.post("/api/subjects/"+sid+"/quizzes",json={}).status_code,503)
        self.assertEqual(self.client.get("/api/subjects/"+sid+"/resources").json()["mode"],"unavailable")

    def test_all_builtin_courses_without_keys(self):
        for name in ("Python", "SQL", "ML", "DBMS", "DSA", "OOPS"):
            with self.subTest(subject=name):
                sid=self.client.post("/api/subjects",json={"name":name}).json()["id"]
                base="/api/subjects/"+sid
                detail=self.client.get(base).json()
                chapters=curriculum.chapters(name)
                self.assertEqual(len(detail["topics"]),len(chapters))
                self.assertGreaterEqual(len(chapters),5)
                self.assertEqual(detail["builtin_chapters"],[c[0] for c in chapters])
                for t,_,body,_ in chapters:
                    r=self.client.get(base+"/lesson",params={"topic":t})
                    self.assertEqual(r.status_code,200,r.text)
                    self.assertEqual(r.json()["body"],body)
                    self.assertEqual(r.json()["mode"],"curated")
                    r=self.client.post(base+"/quizzes",json={"count":5,"focus":t,"kind":"practice"})
                    self.assertEqual(r.status_code,200,r.text)
                    self.assertTrue(r.json()["questions"])
                    self.assertTrue(all(q["topic"]==t for q in r.json()["questions"]))
                questions=curriculum.quiz(name,20)
                self.assertEqual(len(learning.validate_questions(questions,20)),20)
                self.assertEqual({q["topic"] for q in questions},{c[0] for c in chapters})
                self.assertEqual({q["difficulty"] for q in questions},{"basic","intermediate","advanced"})
                r=self.client.post(base+"/quizzes",json={"count":20})
                self.assertEqual(r.status_code,200,r.text)
                quiz=r.json()
                r=self.client.post(base+"/quizzes/"+quiz["id"]+"/submit",json={"answers":[q["answer"] for q in questions]})
                self.assertEqual(r.json()["score"],100)
                t=detail["topics"][0]
                self.assertEqual(self.client.patch(base+"/topics/"+t["id"],json={"completed":True}).status_code,200)
                self.assertEqual(self.client.get(base).json()["topics"][0]["completed"],1)
                self.assertEqual(self.client.get(base+"/resources").json()["mode"],"curated")
                r=self.client.post(base+"/tutor",json={"message":"Teach me "+t["title"]})
                self.assertEqual(r.status_code,200,r.text)
                self.assertIn(t["title"],r.json()["answer"])
                self.assertEqual(r.json()["tools"],["read_builtin_lesson"])
                self.assertEqual(self.client.post(base+"/quizzes",json={"count":5,"focus":"photosynthesis"}).status_code,400)
                self.assertEqual(self.client.get(base+"/lesson",params={"topic":"photosynthesis"}).status_code,404)
                self.assertEqual(TestClient(app).get(base+"/lesson",params={"topic":t["title"]}).status_code,401)

    def test_question_validation(self):
        q={"topic":"Arrays","difficulty":"basic","question":"What is the complexity?","options":["O(1)","O(n)","O(n²)","O(log n)"],"answer":0,"explanation":"Direct access."}
        self.assertEqual(learning.validate_questions([q],1)[0],q)
        with self.assertRaises(llm.AIError):
            learning.validate_questions([{**q,"answer":4}],1)
        with self.assertRaises(llm.AIError):
            learning.validate_questions([{**q,"options":["a","a","b","c"]}],1)

    def test_llm_router_uses_profile_and_resources_with_mock(self):
        with patch.object(llm,"configured",return_value=True), patch.object(llm,"complete",side_effect=[{"tools":["read_progress","search_resources"],"query":"graph BFS"},"Start with queue traversal. [W1]"]) as model, patch.object(learning,"resources",return_value={"mode":"live","items":[{"title":"Example","url":"https://example.org","description":"Graph tutorial","type":"Website"}]}):
            r=self.client.post(self.base+"/tutor",json={"message":"Teach me BFS using online sources."})
            self.assertEqual(r.status_code,200,r.text)
            self.assertEqual(r.json()["tools"],["read_progress","search_resources"])
            self.assertEqual(r.json()["sources"][0]["id"],"W1")
            self.assertEqual(model.call_count,2)

    def test_home_served(self):
        self.assertEqual(self.client.get("/").status_code,200)
        self.assertIn("EduHelper",self.client.get("/").text)
        self.assertEqual(self.client.get("/app.js").status_code,200)

if __name__=="__main__":
    unittest.main()
