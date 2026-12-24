"use strict";
const $ = (s,root=document)=>root.querySelector(s);
const main=$("#main"), dialog=$("#subject-dialog");
const state={user:null,config:{},subjects:[],subject:null,selected:localStorage.getItem("eduhelper_subject"),page:"home",quiz:null,result:null,preview:null,docOutput:null,resources:null,tutorResult:null,busy:false};
const esc=(v)=>String(v??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
const safeUrl=(url)=>{try{const u=new URL(url);return ["https:","http:"].includes(u.protocol)?esc(u.href):"#"}catch{return "#"}};
const pct=(n,d)=>d?Math.round(n/d*100):0;
const progress=(v,green=false)=>'<div class="progress '+(green?"green":"")+'"><span style="width:'+Math.min(100,Math.max(0,Number(v)||0))+'%"></span></div>';
const btn=(label,action,kind="primary",extra="")=>'<button type="button" class="'+kind+'" data-action="'+action+'" '+extra+'>'+label+'</button>';
const heading=(title,sub,action="")=>'<div class="heading"><div><div class="eyebrow">'+esc(state.subject?.name||"Your workspace")+'</div><h1>'+title+'</h1><p class="muted">'+sub+'</p></div>'+action+'</div>';
const empty=(title,desc,action="")=>'<div class="empty"><h3>'+title+'</h3><p>'+desc+'</p>'+action+'</div>';
const note=(text)=>'<div class="notice">'+esc(text)+'</div>';
const loading='<div class="loader"><span class="spin"></span> Working on your request…</div>';
let toastTimer;
function toast(text){const el=$("#toast");el.textContent=text;el.classList.add("show");clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove("show"),4000)}
async function api(path,method="GET",body){
 const opt={method,credentials:"same-origin"};
 if(body!==undefined){if(body instanceof FormData)opt.body=body;else{opt.headers={"Content-Type":"application/json"};opt.body=JSON.stringify(body)}}
 const res=await fetch("/api"+path,opt);
 const data=await res.json().catch(()=>({detail:"Unexpected server response."}));
 if(!res.ok){
  const message=typeof data.detail==="string"?data.detail:JSON.stringify(data.detail);
  if(res.status===401&&state.user&&!path.startsWith("/auth/"))showAuth("Your session has ended. Please sign in again.");
  const error=Error(message);error.status=res.status;throw error;
 }
 return data;
}
function base(){if(!state.subject)throw Error("Create or choose a subject first.");return "/subjects/"+state.subject.id}
async function refresh(){
 state.subjects=await api("/subjects");
 if(state.selected&&!state.subjects.some(s=>s.id===state.selected))state.selected=null;
 if(!state.selected&&state.subjects.length)state.selected=state.subjects[0].id;
 state.subject=state.selected?await api("/subjects/"+state.selected):null;
 if(state.selected)localStorage.setItem("eduhelper_subject",state.selected);
 sidebar();
}
function sidebar(){
 $("#status").innerHTML='<span class="dot '+(state.config.llm?"live":"")+'"></span>'+(state.config.llm?"Live AI enabled":"Offline learning");
 $("#subjects").innerHTML=state.subjects.map(s=>'<button class="subject-btn '+(s.id===state.selected?"active":"")+'" data-subject="'+esc(s.id)+'"><span class="subject-icon">'+esc(s.name[0].toUpperCase())+'</span><span class="subject-name">'+esc(s.name)+'</span></button>').join("")||'<p class="muted tiny" style="padding:8px">No subjects yet</p>';
 document.querySelectorAll(".nav-btn").forEach(el=>el.classList.toggle("active",el.dataset.nav===state.page));
 $("#breadcrumb").textContent="Workspace / "+({home:"Overview",roadmap:"Learning roadmap",assessment:"Assessments",documents:"Study materials",resources:"Explore resources",tutor:"AI tutor"}[state.page]);
}
function resetTransient(){Object.assign(state,{quiz:null,result:null,preview:null,docOutput:null,resources:null,tutorResult:null,focus:"",docFocus:"",quizDoc:"",resourceFocus:"",tutorDraft:"",lesson:null})}
function nav(page){state.page=page;render();window.scrollTo({top:0,behavior:"instant"})}
function metric(name,val,foot){return '<div class="card metric"><small>'+name+'</small><div class="value">'+val+'</div><small>'+foot+'</small></div>'}
function modeCard(icon,title,desc,action,label){return '<div class="card mode-card"><div class="mode-icon">'+icon+'</div><h2>'+title+'</h2><p>'+desc+'</p>'+btn(label,action,"secondary")+'</div>'}
function builtinButtons(){
 return (state.config.builtin_subjects||[]).map(name=>btn(esc(name),"builtin-subject","secondary",'data-name="'+esc(name)+'"')).join("");
}
function home(){
 const s=state.subject;
 const topics=s?.topics||[], attempts=s?.attempts||[], done=topics.filter(t=>t.completed).length, assessed=topics.filter(t=>t.mastery!==null), mastery=assessed.length?Math.round(assessed.reduce((a,t)=>a+t.mastery,0)/assessed.length):null;
 let next=topics.find(t=>!t.completed);
 const cards='<div class="grid two">'+modeCard("☷","Learn from study material","Upload lecture notes or PDFs, create structured notes, ask questions and generate grounded quizzes.","go-documents","Upload materials →")+modeCard("◎","Learn from a topic","Take a diagnostic quiz, identify learning gaps, build a roadmap and discover helpful resources.","go-assessment","Start assessment →")+'</div>';
 const weak=attempts.at(-1)?.breakdown?.slice().sort((a,b)=>a.percent-b.percent).slice(0,4)||[];
 return '<div class="hero"><div><div class="eyebrow">PERSONALIZED LEARNING</div><h1>'+ (s?"Ready to keep learning?":"Learn at your own pace.")+'</h1><p>'+(s?'Your active subject is <strong>'+esc(s.name)+'</strong>. Assess your current knowledge, learn the next concept and keep track of your progress.':"Build a study space around any topic or learning material. EduHelper helps you find gaps and plan your next steps.")+'</p><div class="toolbar">'+btn(s?"Continue learning →":"Create a subject →",s?"go-roadmap":"new-subject")+(!s?btn("Try DSA demo","demo","secondary"):"")+'</div></div><div class="hero-art" aria-hidden="true"><span>✧</span></div></div>'+
 '<div class="grid four">'+metric("Subjects",state.subjects.length,"Active study spaces")+metric("Roadmap completion",pct(done,topics.length)+"%",done+" of "+topics.length+" topics")+metric("Quiz attempts",attempts.length,"In this subject")+metric("Estimated mastery",mastery===null?"—":mastery+"%",assessed.length+" assessed topics")+'</div>'+
 '<div class="section-title"><h2>Built-in courses</h2><span class="muted small">No API key needed</span></div><div class="card"><div class="toolbar" style="flex-wrap:wrap">'+builtinButtons()+'</div></div>'+
 '<div class="section-title"><h2>Start learning</h2>'+btn("+ New subject","new-subject","ghost")+'</div>'+cards+
 '<div class="section-title"><h2>Your next steps</h2></div><div class="split"><div class="card"><div class="row"><h3>Learning roadmap</h3><span class="badge">'+done+'/'+topics.length+'</span></div><div style="margin:15px 0">'+progress(pct(done,topics.length))+'</div>'+
 (next?'<h3>'+esc(next.title)+'</h3><p class="muted small">'+esc(next.description)+'</p><div class="toolbar" style="margin-top:13px">'+btn("Continue roadmap","go-roadmap","secondary")+'</div>':empty(topics.length?"All topics completed!":"Build your learning plan",topics.length?"Try a targeted revision quiz to check your understanding.":"A personalized checklist helps you learn in order.",btn("View roadmap","go-roadmap","secondary")))+'</div><div class="card"><h3>Knowledge gaps</h3><div class="line"></div>'+(weak.length?weak.map(t=>'<div class="stack" style="gap:5px;margin-bottom:12px"><div class="row"><span class="small">'+esc(t.topic)+'</span><strong class="small">'+t.percent+'%</strong></div>'+progress(t.percent,t.percent>=75)+'</div>').join(""):empty("No results yet","Take an assessment to discover gaps."))+'</div></div>';
}
function roadmap(){
 const topics=state.subject.topics, done=topics.filter(t=>t.completed).length;
 const builtIn=state.subject.builtin_chapters?.length;
 const lesson=state.lesson;
 const preview=state.preview?'<div class="card" style="margin-bottom:16px"><div class="row"><h2>Review your proposed plan</h2>'+btn("Discard","discard-plan","ghost")+'</div><p class="muted small">Edit the topic names and objectives, then approve your roadmap. Matching existing topics keep their progress.</p><form id="save-roadmap" class="form-grid" style="margin-top:15px">'+state.preview.map((t,i)=>'<div class="field"><label>Topic '+(i+1)+'</label><input required maxlength="150" name="title" value="'+esc(t.title)+'"><input required maxlength="600" name="description" value="'+esc(t.description)+'"></div>').join("")+'<button class="primary" type="submit">Approve and save roadmap</button></form></div>':"";
 return heading("Your learning roadmap","Track completed topics separately from estimated understanding.")+
 '<div class="card" style="margin-bottom:16px"><div class="row"><div><div class="eyebrow">COMPLETION</div><h1>'+pct(done,topics.length)+'%</h1><p class="muted">'+done+' of '+topics.length+' topics checked off</p></div><span class="badge green">'+esc(state.subject.level)+'</span></div><div style="margin-top:18px">'+progress(pct(done,topics.length),true)+'</div></div>'+
 '<div class="card" style="margin-bottom:16px"><form id="plan-form" class="form-grid"><div class="field"><label for="plan-focus">'+(builtIn&&!state.config.llm?"Built-in learning plan":"Customize your plan")+'</label><input id="plan-focus" placeholder="Optional: e.g. prepare for interviews" maxlength="400" '+(builtIn&&!state.config.llm?"disabled":"")+'></div><button type="submit" class="secondary">'+(builtIn&&!state.config.llm?"Review built-in roadmap":"Generate personalized roadmap")+'</button></form></div>'+preview+
 (lesson?'<section class="card" style="margin-bottom:16px" id="builtin-lesson"><div class="row"><h2>'+esc(lesson.title)+'</h2>'+btn("Close","close-lesson","ghost")+'</div><p class="muted small">Built-in lesson · '+esc(lesson.description)+'</p><div class="answer" style="margin:16px 0">'+esc(lesson.body)+'</div>'+btn("Practice this chapter","practice-topic","secondary",'data-topic="'+esc(lesson.title)+'"')+'</section>':"")+
 '<div class="card"><div class="row"><h2>Topics to learn</h2><span class="muted small">Tick when finished</span></div>'+
 (topics.length?topics.map(t=>'<div class="topic-row '+(t.completed?"done":"")+'"><input type="checkbox" aria-label="Complete '+esc(t.title)+'" data-complete="'+esc(t.id)+'" '+(t.completed?"checked":"")+'><div class="topic-main"><h3>'+esc(t.title)+'</h3><p>'+esc(t.description)+'</p><span class="badge '+(t.mastery!==null?(t.mastery>=75?"green":"orange"):"")+'">'+(t.mastery===null?"Not assessed":"Mastery estimate: "+t.mastery+"%")+'</span></div><div class="actions">'+btn("Study","study-topic","ghost",'data-topic="'+esc(t.title)+'"')+btn("Practice","practice-topic","secondary",'data-topic="'+esc(t.title)+'"')+'</div></div>').join(""):empty("No roadmap yet","Generate a plan above, review it, and approve it to begin tracking."))+'</div>';
}
function docsOptions(selected=""){return '<option value="">No document (topic-based)</option>'+state.subject.documents.map(d=>'<option value="'+esc(d.id)+'" '+(d.id===selected?"selected":"")+'>'+esc(d.name)+'</option>').join("")}
function assessment(){
 const a=state.subject.attempts||[], q=state.quiz, r=state.result;
 let html=heading("Assess your knowledge","Start with 15–20 questions, then practice weak areas and reassess.");
 if(!q&&!r){
  html+='<div class="card"><form id="quiz-form" class="form-grid"><div class="grid two"><div class="field"><label for="quiz-kind">Assessment type</label><select id="quiz-kind"><option value="diagnostic">Diagnostic (estimate level)</option><option value="practice" '+(state.focus?"selected":"")+'>Targeted practice</option><option value="revision">Revision</option></select></div><div class="field"><label for="quiz-count">Questions</label><select id="quiz-count"><option value="20">20 questions</option><option value="15">15 questions</option><option value="10">10 questions</option><option value="5" '+(state.focus?"selected":"")+'>5 questions</option></select></div></div><div class="field"><label for="quiz-focus">Focus (optional)</label><input id="quiz-focus" maxlength="400" placeholder="e.g. graph traversal" value="'+esc(state.focus||"")+'"></div><div class="field"><label for="quiz-document">Source material</label><select id="quiz-document">'+docsOptions(state.quizDoc||"")+'</select></div><button class="primary" type="submit">Generate assessment →</button></form></div>';
  if(!state.config.llm)html+=note("Built-in CS subjects have prepared diagnostic and chapter quizzes. Chapter practice uses up to the requested number of available questions. Custom topics and document quizzes require an LLM key.");
 }
 if(q&&!r){
  html+='<div class="card"><div class="row"><h2>'+q.questions.length+' questions</h2>'+btn("Cancel","reset-quiz","ghost")+'</div><form id="answer-form">'+q.questions.map((item,i)=>'<fieldset class="quiz-item" style="border:0;border-bottom:1px solid var(--line);margin:0;padding-inline:0"><legend class="tiny muted">'+esc(item.topic)+' · '+esc(item.difficulty)+'</legend><h3>'+(i+1)+'. '+esc(item.question)+'</h3><div class="options">'+item.options.map((o,j)=>'<label class="option"><input required type="radio" name="q'+i+'" value="'+j+'" '+(q.answers?.[i]===j?"checked":"")+'>'+esc(o)+'</label>').join("")+'</div></fieldset>').join("")+'<button class="primary block" type="submit" style="margin-top:13px">Submit and view feedback</button></form></div>';
 }
 if(r){
  html+='<div class="card"><div class="row"><div><div class="eyebrow">ASSESSMENT RESULT</div><h1>'+r.score+'%</h1><p class="muted">'+r.correct+' of '+r.total+' correct</p></div><span class="badge">'+esc(r.level)+' · estimated</span></div><div style="margin:16px 0">'+progress(r.score,true)+'</div><div class="toolbar">'+btn("Build roadmap","go-roadmap")+btn("Explore resources","go-resources","secondary")+btn("New assessment","reset-quiz","ghost")+'</div></div>'+
  '<div class="section-title"><h2>Topic analysis</h2></div><div class="card stack">'+r.breakdown.map(t=>'<div><div class="row"><h3>'+esc(t.topic)+'</h3><span class="small">'+t.correct+'/'+t.total+' · '+t.percent+'%</span></div>'+progress(t.percent,t.percent>=75)+'</div>').join("")+'<p class="muted small">A short assessment gives an initial estimate; it does not establish mastery.</p></div>'+
  '<div class="section-title"><h2>Review and feedback</h2></div><div class="card stack">'+r.review.map(item=>'<div class="review '+(item.is_correct?"correct":"wrong")+'"><h3>'+esc(item.question)+'</h3><p class="small">Your answer: '+esc(item.selected)+'</p><p class="small"><strong>Correct:</strong> '+esc(item.correct)+'</p><p>'+esc(item.explanation)+'</p></div>').join("")+'</div>';
 }
 html+='<div class="section-title"><h2>Assessment history</h2><span class="muted small">'+a.length+' attempts</span></div><div class="card">'+(a.length?'<div class="chart">'+a.slice(-12).map((v,i)=>'<div class="chart-bar" style="height:'+Math.max(2,v.score)+'%" title="Quiz '+(i+1)+': '+v.score+'%"><span>'+v.score+'%</span></div>').join("")+'</div><p class="muted small">Quiz scores over time (up to 12 recent attempts)</p>':empty("No attempts yet","Your scores will appear here after submission."))+'</div>';
 return html;
}
function sources(s){return s?.length?'<div class="line"></div><h3>Sources</h3><div class="stack" style="margin-top:10px">'+s.map(x=>'<div class="source"><strong>['+esc(x.id)+'] '+(x.url?'<a href="'+safeUrl(x.url)+'" target="_blank" rel="noopener noreferrer">'+esc(x.name)+'</a>':esc(x.name)+' · p. '+esc(x.page))+'</strong><p class="muted">'+esc(x.excerpt||"")+'</p></div>').join("")+'</div>':""}
function documents(){
 const docs=state.subject.documents;
 return heading("Study materials","Turn lecture notes, PDFs or text files into usable learning material.")+
 '<div class="split"><div class="card"><h2>Upload material</h2><p class="muted small" style="margin:6px 0 14px">PDF, TXT, MD · searchable text · up to 12 MB</p><form id="upload-form" class="form-grid"><div class="upload"><input type="file" name="file" required accept=".pdf,.txt,.md" aria-label="Choose study material"></div><button class="primary" type="submit">Upload and index</button></form><p class="hint" style="margin-top:8px">Text is stored locally. If configured, model APIs may receive relevant excerpts.</p></div><div class="card"><h2>Your files</h2><div class="line"></div>'+(docs.length?docs.map(d=>'<div class="row" style="margin:8px 0"><div><h3>'+esc(d.name)+'</h3><p class="muted small">'+d.pages+' page(s)</p></div><span class="badge green">Indexed</span></div>').join(""):empty("No materials","Upload a file to make it searchable."))+'</div></div>'+
 (docs.length?'<div class="section-title"><h2>Study with your material</h2></div><div class="card"><form id="doc-form" class="form-grid"><div class="grid two"><div class="field"><label for="doc-id">Document</label><select id="doc-id">'+docs.map(d=>'<option value="'+esc(d.id)+'">'+esc(d.name)+'</option>').join("")+'</select></div><div class="field"><label for="doc-task">Task</label><select id="doc-task"><option value="notes">Structured study notes</option><option value="questions">Theoretical questions</option><option value="answer">Answer a doubt</option><option value="quiz">Generate MCQ quiz</option></select></div></div><div class="field"><label for="doc-focus">Chapter, topic or question (optional)</label><textarea id="doc-focus" maxlength="1000" placeholder="e.g. Chapter 2: Explain the key concepts">'+esc(state.docFocus||"")+'</textarea></div><button class="primary" type="submit">Generate study material →</button></form></div>':"")+
 (state.docOutput?'<div class="section-title"><h2>Study output</h2><span class="badge">'+esc(state.docOutput.mode)+'</span></div><div class="card"><div class="answer">'+esc(state.docOutput.answer)+'</div>'+sources(state.docOutput.sources)+'</div>':"");
}
function resources(){
 const data=state.resources, weak=state.subject.attempts.at(-1)?.breakdown?.slice().sort((a,b)=>a.percent-b.percent)[0];
 return heading("Explore learning resources","Find websites, tutorials, videos and tools matched to your subject and level.")+
 '<div class="card"><form id="resource-form" class="form-grid"><div class="field"><label for="resource-focus">Focus topic</label><input id="resource-focus" maxlength="250" placeholder="e.g. BFS tutorials and interactive visualizations" value="'+esc(state.resourceFocus||weak?.topic||"")+'"></div><button class="primary" type="submit">Find relevant resources →</button></form></div>'+
 (data?'<div class="section-title"><h2>Recommendations</h2><span class="badge">'+esc(data.mode)+'</span></div><div class="card stack">'+(data.items.length?data.items.map(r=>'<article class="resource-card"><div class="row"><h3>'+esc(r.title)+'</h3><span class="badge">'+esc(r.type)+'</span></div><p>'+esc(r.description)+'</p><a href="'+safeUrl(r.url)+'" target="_blank" rel="noopener noreferrer">Open resource ↗</a></article>').join(""):empty("No live results","Configure the Tavily API key for web-based resource discovery."))+'</div>':"")+
 note(state.config.search?"Live results are drawn from the search provider; inspect sources for correctness and relevance.":"Without a search key, built-in courses have curated resource links. Configure TAVILY_API_KEY for live discovery.");
}
function tutor(){
 const msgs=state.subject.messages;
 return heading("Your AI tutor","Learn with examples, ask follow-up questions and get teaching adapted to your current level.")+
 '<div class="card"><div class="row"><h2>Study conversation</h2><span class="badge">'+esc(state.subject.level)+'</span></div><div class="line"></div><div class="chat-pane" id="chat-pane">'+(msgs.length?msgs.map(m=>'<div class="message '+esc(m.role)+'"><strong class="small">'+(m.role==="student"?"You":"EduHelper")+'</strong>\n'+esc(m.content)+'</div>').join(""):empty("What would you like to learn?","Ask for a simple explanation, a worked example, or help with a topic you find difficult."))+'</div>'+
 (state.tutorResult?'<div class="notice">Tools used: '+esc(state.tutorResult.tools.join(" → "))+'</div>'+sources(state.tutorResult.sources):"")+
 '<form id="tutor-form" class="form-grid"><div class="field"><label for="tutor-doc">Optional source</label><select id="tutor-doc">'+docsOptions()+'</select></div><div class="chat-form"><textarea id="tutor-message" required minlength="2" maxlength="2000" placeholder="Ask EduHelper to teach or help you..." aria-label="Message">'+esc(state.tutorDraft||"")+'</textarea><button class="primary" type="submit">Send →</button></div></form></div>'+
 note(state.config.llm?"AI answers can be incorrect. Check important claims against your course material and sources.":"Offline mode can show built-in chapter lessons or retrieve uploaded excerpts. Configure an LLM key for open-ended tutoring and web-grounded lessons.");
}
function render(){
 if(!state.user)return;
 sidebar();
 if(!state.subject&&state.page!=="home"){ main.innerHTML=heading("Create a learning space","Choose a subject to get started.")+empty("No subject selected","Choose a built-in course or create a custom subject.",btn("Create subject","new-subject")+btn("Try DSA demo","demo","secondary"));return}
 main.innerHTML=({home,roadmap,assessment,documents,resources,tutor}[state.page]||home)();
 if(state.page==="tutor"){const el=$("#chat-pane");if(el)el.scrollTop=el.scrollHeight}
}
async function run(fn){if(state.busy)return;state.busy=true;main.setAttribute("aria-busy","true");const overlay=document.createElement("div");overlay.className="notice";overlay.textContent="Working…";main.prepend(overlay);document.querySelectorAll("button,input,select,textarea").forEach(el=>{if(!el.disabled&&!el.closest("#auth-screen")){el.disabled=true;el.dataset.busy="true"}});try{await fn();render();if(state.page==="roadmap"&&state.lesson)$("#builtin-lesson")?.scrollIntoView({behavior:"smooth",block:"start"})}catch(e){toast(e.message);overlay.textContent=e.message;overlay.classList.add("error");setTimeout(()=>overlay.remove(),7000)}finally{state.busy=false;main.removeAttribute("aria-busy");if(overlay.isConnected&&!overlay.classList.contains("error"))overlay.remove();document.querySelectorAll("[data-busy]").forEach(el=>{el.disabled=false;delete el.dataset.busy})}}
async function openBuiltin(name){
 const existing=state.subjects.find(s=>s.builtin_course===name||s.name.toLowerCase()===name.toLowerCase());
 if(existing){
  state.selected=existing.id;resetTransient();await refresh();
  if(!state.subject.topics.length&&state.subject.builtin_plan?.length){
   await api(base()+"/roadmap","PUT",{topics:state.subject.builtin_plan});
   await refresh();
  }
  nav("home");
 }
 else await create(name);
}
async function create(name){const s=await api("/subjects","POST",{name});state.selected=s.id;resetTransient();await refresh();nav("home");toast("Learning space created.")}
document.addEventListener("click",e=>{
 const el=e.target.closest("[data-nav],[data-action],[data-subject],#new-subject,#close-dialog");if(!el||state.busy||!state.user)return;
 if(el.matches("#close-dialog")){dialog.close();return}
 if(el.matches("#new-subject")||el.dataset.action==="new-subject"){dialog.showModal();$("#subject-name").focus();return}
 if(el.dataset.nav){e.preventDefault();nav(el.dataset.nav);return}
 if(el.dataset.subject){run(async()=>{state.selected=el.dataset.subject;resetTransient();await refresh();nav("home")});return}
 const action=el.dataset.action;
 if(action?.startsWith("go-")){nav(action.slice(3));return}
 if(action==="demo")run(()=>openBuiltin(state.config.demo_subject||"Data Structures and Algorithms"));
 if(action==="builtin-subject")run(()=>openBuiltin(el.dataset.name));
 if(action==="close-lesson"){state.lesson=null;render();return}
 if(action==="discard-plan"){state.preview=null;render()}
 if(action==="reset-quiz"){state.quiz=null;state.result=null;state.focus="";state.quizDoc="";render()}
 if(action==="study-topic"){
  const topic=el.dataset.topic;
  if(state.subject.builtin_chapters?.some(t=>t.toLowerCase()===topic.toLowerCase())){
   run(async()=>{state.lesson=await api(base()+"/lesson?topic="+encodeURIComponent(topic))});
  }else{state.tutorDraft="Teach me "+topic+" at my current level, with an example.";nav("tutor")}
 }
 if(action==="practice-topic"){state.quiz=null;state.result=null;state.focus=el.dataset.topic;state.quizDoc="";nav("assessment")}
});
document.addEventListener("change",e=>{
 if(e.target.dataset.complete&&!state.busy){
  const el=e.target;
  run(async()=>{try{await api(base()+"/topics/"+el.dataset.complete,"PATCH",{completed:el.checked});await refresh()}catch(err){el.checked=!el.checked;throw err}})
 }
 if(e.target.name?.startsWith("q")&&state.quiz){state.quiz.answers??=[];state.quiz.answers[Number(e.target.name.slice(1))]=Number(e.target.value)}
});
document.addEventListener("submit",e=>{
 const form=e.target;if(!(form instanceof HTMLFormElement))return;e.preventDefault();if(state.busy)return;
 if(!state.user)return;
 if(form.id==="subject-form"){const name=$("#subject-name").value.trim();dialog.close();run(()=>create(name));return}
 if(form.id==="plan-form"){const focus=$("#plan-focus").value;run(async()=>{state.preview=(await api(base()+"/roadmap/preview","POST",{focus})).topics});return}
 if(form.id==="save-roadmap"){const fd=new FormData(form);const titles=fd.getAll("title"),descs=fd.getAll("description");run(async()=>{await api(base()+"/roadmap","PUT",{topics:titles.map((title,i)=>({title,description:descs[i]}))});state.preview=null;await refresh();toast("Roadmap saved.")});return}
 if(form.id==="quiz-form"){const body={count:Number($("#quiz-count").value),kind:$("#quiz-kind").value,focus:$("#quiz-focus").value,document_id:$("#quiz-document").value||null};run(async()=>{state.quiz=await api(base()+"/quizzes","POST",body);state.result=null});return}
 if(form.id==="answer-form"){const answers=state.quiz.questions.map((_,i)=>Number(new FormData(form).get("q"+i)));run(async()=>{state.result=await api(base()+"/quizzes/"+state.quiz.id+"/submit","POST",{answers});await refresh();window.scrollTo({top:0,behavior:"smooth"})});return}
 if(form.id==="upload-form"){const fd=new FormData(form);run(async()=>{const result=await api(base()+"/documents","POST",fd);await refresh();toast(result.chunks+" text chunks indexed.")});return}
 if(form.id==="doc-form"){const document_id=$("#doc-id").value,task=$("#doc-task").value,focus=$("#doc-focus").value;state.docFocus=focus;if(task==="quiz"){state.quiz=null;state.result=null;state.focus=focus;state.quizDoc=document_id;nav("assessment");return}run(async()=>{state.docOutput=await api(base()+"/documents/action","POST",{document_id,task,focus})});return}
 if(form.id==="resource-form"){state.resourceFocus=$("#resource-focus").value;run(async()=>{state.resources=await api(base()+"/resources?focus="+encodeURIComponent(state.resourceFocus))});return}
 if(form.id==="tutor-form"){const message=$("#tutor-message").value,document_id=$("#tutor-doc").value||null;run(async()=>{state.tutorResult=await api(base()+"/tutor","POST",{message,document_id});state.tutorDraft="";await refresh()});return}
});
let authMode="login", authBusy=false;
function authMessage(text=""){
 const el=$("#auth-message");el.textContent=text;el.hidden=!text;
}
function setAuthMode(mode){
 authMode=mode;const registering=mode==="register";
 $("#auth-title").textContent=registering?"Create your account":"Welcome back";
 $("#auth-subtitle").textContent=registering?"Set up your personal learning workspace.":"Sign in to keep learning and access your progress.";
 $("#name-field").hidden=!registering;$("#auth-name").disabled=!registering;$("#auth-name").required=registering;
 const p=$("#auth-password");p.minLength=registering?12:1;p.autocomplete=registering?"new-password":"current-password";p.value="";
 $("#password-hint").hidden=!registering;
 $("#auth-submit").textContent=registering?"Create account":"Sign in";
 $("#auth-switch-text").textContent=registering?"Already have an account?":"New to EduHelper?";
 $("#auth-switch").textContent=registering?"Sign in":"Create account";
 authMessage();
}
function showAuth(message=""){
 state.user=null;state.subjects=[];state.subject=null;state.selected=null;state.page="home";resetTransient();
 localStorage.removeItem("eduhelper_subject");
 if(dialog.open)dialog.close();
 $("#workspace").hidden=true;$("#auth-screen").hidden=false;
 main.textContent="";$("#subjects").textContent="";$("#profile-name").textContent="Student";$("#profile-avatar").textContent="S";
 $("#auth-form").reset();setAuthMode("login");authMessage(message);
}
async function enterWorkspace(user){
 state.user=user;
 state.config=await api("/config");
 $("#builtin-options").innerHTML=(state.config.builtin_subjects||[]).map(n=>'<option value="'+esc(n)+'"></option>').join("");
 state.page="home";resetTransient();await refresh();
 $("#profile-name").textContent=user.name;
 $("#profile-avatar").textContent=user.name.slice(0,1).toUpperCase();
 $("#auth-form").reset();$("#auth-screen").hidden=true;$("#workspace").hidden=false;
 render();
}
$("#auth-switch").addEventListener("click",()=>{if(!authBusy)setAuthMode(authMode==="login"?"register":"login")});
$("#auth-form").addEventListener("submit",async e=>{
 e.preventDefault();if(authBusy)return;
 authBusy=true;const button=$("#auth-submit");button.disabled=true;$("#auth-switch").disabled=true;authMessage();
 const mode=authMode;
 const body={email:$("#auth-email").value.trim(),password:$("#auth-password").value};
 if(mode==="register")body.name=$("#auth-name").value.trim();
 try{
  const user=await api("/auth/"+mode,"POST",body);
  await enterWorkspace(user);
 }catch(error){authMessage(error.message)}
 finally{authBusy=false;button.disabled=false;$("#auth-switch").disabled=false;$("#auth-password").value=""}
});
$("#logout").addEventListener("click",()=>{
 run(async()=>{await api("/auth/logout","POST");showAuth();});
});
(async()=>{
 $("#auth-submit").disabled=true;$("#auth-switch").disabled=true;
 try{await enterWorkspace(await api("/auth/me"))}
 catch(error){
  if(error.status===401)showAuth();
  else showAuth("Unable to connect to EduHelper. Check that the server is running, then refresh.");
 }
 finally{$("#auth-submit").disabled=false;$("#auth-switch").disabled=false}
})();
