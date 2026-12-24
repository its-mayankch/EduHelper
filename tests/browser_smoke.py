"""Offline browser smoke test and reproducible screenshots for documentation."""
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from eduhelper.demo import demo_questions

def screenshot(page, path):
    page.evaluate("window.scrollTo({top: 0, behavior: 'instant'})")
    page.wait_for_function("window.scrollY === 0")
    page.wait_for_function("!document.querySelector('#toast').classList.contains('show')")
    page.screenshot(path=str(path), animations="disabled")

def main():
    with tempfile.TemporaryDirectory() as temp:
        env = {**os.environ, "EDUHELPER_DB": str(Path(temp) / "browser.db"),
               "LLM_API_KEY": "", "TAVILY_API_KEY": "", "EMBEDDING_MODEL": "", "JWT_SECRET": "", "COOKIE_SECURE": "false"}
        url = "http://127.0.0.1:8765"
        server = subprocess.Popen([sys.executable, "-m", "uvicorn", "eduhelper.main:app",
                                   "--host", "127.0.0.1", "--port", "8765"], env=env)
        try:
            for _ in range(80):
                try:
                    with urllib.request.urlopen(url + "/api/config", timeout=1):
                        break
                except OSError:
                    time.sleep(.25)
            else:
                raise RuntimeError("The app did not start")
            out = Path("screenshots")
            out.mkdir(exist_ok=True)
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True, executable_path=os.getenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE") or None)
                page = browser.new_page(viewport={"width": 1440, "height": 960},
                                        device_scale_factor=1)
                errors = []
                page.on("pageerror", lambda error: errors.append(str(error)))
                page.goto(url)
                page.get_by_role("button", name="Sign in", exact=True).wait_for()
                screenshot(page, out / "login.png")
                page.get_by_role("button", name="Create account", exact=True).click()
                page.get_by_label("Name", exact=True).fill("Demo Student")
                page.get_by_label("Email address").fill("demo@example.test")
                page.get_by_label("Password", exact=True).fill("browser-test-password")
                page.get_by_role("button", name="Create account", exact=True).click()
                page.get_by_role("button", name="Log out", exact=True).wait_for()
                page.get_by_role("button", name="Try DSA demo").click()
                page.get_by_text("Ready to keep learning?").wait_for()
                page.get_by_role("button", name="Assessments").click()
                page.locator("#quiz-count").select_option("15")
                page.get_by_role("button", name="Generate assessment").click()
                page.get_by_text("15 questions", exact=True).wait_for()
                for i, question in enumerate(demo_questions(15)):
                    # Mixed sample answers demonstrate strengths and gaps.
                    choice = (question["answer"] + 1) % 4 if i in {3, 8, 10, 12, 14} else question["answer"]
                    page.locator(f'input[name=q{i}][value="{choice}"]').check()
                page.get_by_role("button", name="Submit and view feedback").click()
                page.get_by_text("ASSESSMENT RESULT").wait_for()
                screenshot(page, out / "assessment.png")
                page.get_by_role("button", name="Build roadmap").click()
                page.get_by_role("button", name="Review built-in roadmap").click()
                page.get_by_text("Review your proposed plan").wait_for()
                page.get_by_role("button", name="Approve and save roadmap").click()
                page.get_by_text("0 of 6 topics checked off").wait_for()
                page.get_by_role("checkbox", name="Complete Arrays", exact=True).check()
                page.get_by_text("1 of 6 topics checked off").wait_for()
                page.get_by_role("checkbox", name="Complete Linked lists", exact=True).check()
                page.get_by_text("2 of 6 topics checked off").wait_for()
                screenshot(page, out / "roadmap.png")
                page.reload()
                page.get_by_text("Ready to keep learning?").wait_for()
                screenshot(page, out / "dashboard.png")
                page.get_by_role("button", name="Learning roadmap").click()
                page.get_by_text("2 of 6 topics checked off").wait_for()
                page.get_by_role("button", name="Study materials").click()
                page.get_by_label("Choose study material").set_input_files("examples/graph_notes.txt")
                page.get_by_role("button", name="Upload and index").click()
                page.get_by_text("Indexed", exact=True).wait_for()
                page.locator("#doc-task").select_option("answer")
                page.locator("#doc-focus").fill("Breadth-first search queue")
                page.get_by_role("button", name="Generate study material").click()
                page.get_by_role("heading", name="Sources").wait_for()
                page.get_by_role("button", name="Explore resources").click()
                page.get_by_role("button", name="Find relevant resources").click()
                page.get_by_role("heading", name="VisuAlgo").wait_for()
                page.get_by_role("button", name="AI tutor").click()
                page.locator("#tutor-message").fill("How does BFS use a queue?")
                page.get_by_role("button", name="Send").click()
                page.get_by_text("Tools used: retrieve_documents").wait_for()
                page.get_by_role("button", name="Overview").click()
                page.get_by_role("button", name="Python", exact=True).click()
                page.get_by_role("button", name="Learning roadmap").click()
                page.get_by_text("0 of 5 topics checked off").wait_for()
                page.get_by_role("button", name="Study", exact=True).first.click()
                page.locator("#builtin-lesson").get_by_text("Built-in lesson",exact=False).wait_for()
                page.get_by_role("button", name="Practice this chapter").click()
                page.get_by_role("button", name="Generate assessment").click()
                page.get_by_text("5 questions", exact=True).wait_for()
                for i in range(5):
                    page.locator(f'input[name=q{i}][value="0"]').check()
                page.get_by_role("button", name="Submit and view feedback").click()
                page.get_by_text("ASSESSMENT RESULT").wait_for()
                page.get_by_role("button", name="Build roadmap").click()
                page.get_by_role("checkbox", name="Complete Variables and data types").check()
                page.get_by_text("1 of 5 topics checked off").wait_for()
                page.reload()
                page.get_by_role("button", name="Learning roadmap").click()
                page.get_by_text("1 of 5 topics checked off").wait_for()
                page.get_by_role("button", name="Log out", exact=True).click()
                page.get_by_role("heading", name="Welcome back").wait_for()
                page.get_by_label("Email address").fill("demo@example.test")
                page.get_by_label("Password", exact=True).fill("browser-test-password")
                page.get_by_role("button", name="Sign in", exact=True).click()
                page.get_by_role("button", name="Log out", exact=True).wait_for()
                page.locator("#subjects").get_by_role("button", name="Python", exact=False).click()
                page.get_by_role("button", name="Learning roadmap").click()
                page.get_by_text("1 of 5 topics checked off").wait_for()
                assert not errors, errors
                browser.close()
            print("Browser smoke test passed; screenshots saved.")
        finally:
            server.terminate()
            try:
                server.wait(timeout=5)
            except subprocess.TimeoutExpired:
                server.kill()

if __name__ == "__main__":
    main()
