"""Identical analysis outcomes and priority reuse under optimization (#64)."""

import pytest
from browser_documents import navigate
from playwright.sync_api import sync_playwright
from test_report_layout import ROOT, STANDARD_FIXTURE, launch_browser

# Reference full search loops (updated for #133 fallback sorting and window metadata).
REFERENCES = r"""
function referencePeers(employees,rows,s){
 const filled=(e,key)=>{
   const values=rows.filter(r=>employeeKey(r)===e.__key).map(r=>r[key]);
   return values.length>0&&hasValue(values[0])&&values.every(x=>x===values[0]);
 };
 const value=(e,key)=>key===PEER_DAY_RATE?e.__activeDayRate:e[key];
 const metrics=[
  ['team','Escalaties','Teammediaan escalaties','Q1 tot Q3 volume / team',
    'Ratio volume / team'],
  ['team','Unieke cliënten','Teammediaan cliënten','Q1 tot Q3 cliënten / team',
    'Ratio cliënten / team'],
  ['role','Escalaties','Deskundigheidsmediaan escalaties','Q1 tot Q3 volume / deskundigheid',
    'Ratio volume / deskundigheid'],
  ['both','Escalaties','Combinatiemediaan escalaties','Q1 tot Q3 volume / team+deskundigheid',
    'Ratio volume / team+deskundigheid'],
  ['team',PEER_DAY_RATE,'Teammediaan per actieve dag','Q1 tot Q3 per actieve dag / team',
    'Ratio per actieve dag / team'],
  ['role',PEER_DAY_RATE,'Deskundigheidsmediaan per actieve dag',
    'Q1 tot Q3 per actieve dag / deskundigheid',
    'Ratio per actieve dag / deskundigheid']
 ];
 return employees.map(e=>{
   const team=filled(e,'employeeTeam'),role=filled(e,'expertise'),others=employees.filter(p=>p!==e);
   const t=team?others.filter(p=>p.Team===e.Team&&filled(p,'employeeTeam')):[];
   const d=role?others.filter(p=>p.Deskundigheid===e.Deskundigheid&&filled(p,'expertise')):[];
   const b=t.filter(p=>d.includes(p));
   const peerKeys=[...new Set([e,...t,...d].map(p=>p.__key))];
   const stats={'Team peers':t.length,'Deskundigheid peers':d.length,
     'Team+deskundigheid peers':b.length};
   for(const [which,key,center,spread,ratioCol] of metrics){
     const peers={team:t,role:d,both:b}[which];
     const values=peers.map(p=>value(p,key)).filter(Number.isFinite).sort((a,b)=>a-b);
     const own=value(e,key);
     const med=values.length>=s.peerGroupMinSize?median(values):null;
     const q=f=>{
       const position=f*(values.length-1);
       const integer=Math.floor(position),weight=position-integer;
       return (1-weight)*values[integer]+weight*values[Math.ceil(position)];
     };
     stats[center]=med===null?'':round(med,2);
     stats[spread]=med===null?'':`${fmt(round(q(.25),2))} tot ${fmt(round(q(.75),2))}`;
     stats[ratioCol]=own===null||!med?'':round(own/med,2);
     if(key===PEER_DAY_RATE){
       const col=which==='team'
         ?'Team peers met actieve dagen':'Deskundigheid peers met actieve dagen';
       stats[col]=values.length;
     }
   }
   return {key:e.__key,peerKeys,stats};
 }).sort((a,b)=>a.key.localeCompare(b.key));
}
function referenceBursts(rows,
s){
const groups=new Map();
rows.forEach(r=>{
if(!r.started)return;
const k=employeeKey(r);
if(!k)return;
if(!groups.has(k))groups.set(k,
[]);
groups.get(k).push(r)}
);
const out=[];
for(const [k,
events0] of groups){
const events=[...events0].sort((a,
b)=>a.started.epoch-b.started.epoch);
let left=0,
best=null;
const qualifyingDays=new Set();
for(let right=0;
right<events.length;
right++){
while(events[right].started.epoch-events[left].started.epoch>s.burstWindowMinutes*60000)left++;
const slice=events.slice(left,
right+1),
targets=new Set(slice.map(targetKey).filter(Boolean)),
clients=new Set(slice.filter(isClient).map(r=>r.targetId).filter(hasValue));
const candidate={
count:slice.length,
targets:targets.size,
clients:clients.size,
start:slice[0].started,
end:slice.at(-1).started,
rows:slice}
;
if(candidate.count>=s.burstThreshold)qualifyingDays.add(candidate.end.dateKey);
if(!best||
candidate.count>best.count||
(candidate.count===best.count&&candidate.targets>best.targets)||
(candidate.count===best.count&&candidate.targets===best.targets&&
 candidate.end.epoch-candidate.start.epoch<best.end.epoch-best.start.epoch))best=candidate}
if(best&&best.count>=s.burstThreshold){
out.push(bindEmployeeKey({
Medewerker:mostCommon(best.rows.map(r=>r.userName))||
k,
Medewerkernummer:mostCommon(best.rows.map(r=>r.employeeNumber)),
Team:mostCommon(best.rows.map(r=>r.employeeTeam)),
Deskundigheid:mostCommon(best.rows.map(r=>r.expertise)),
'Max escalaties in venster':best.count,
'Unieke doelen in venster':best.targets,
'Unieke cliënten in venster':best.clients,
'Minimum escalaties':s.burstThreshold,
'Dagen met patroon':qualifyingDays.size,
'Verstreken (sec.)':(best.end.epoch-best.start.epoch)/1000,
'Venster (min.)':s.burstWindowMinutes,
'Start venster':best.start.display,
'Einde venster':best.end.display,
__rows:best.rows}
,
k))}
}
return out.sort((a,
b)=>b['Max escalaties in venster']-a['Max escalaties in venster']||
b['Unieke doelen in venster']-a['Unieke doelen in venster'])}
function referenceClusters(rows,
s){
const groups=new Map();
rows.forEach(r=>{
if(!r.started||
!isClient(r)||
!hasValue(r.targetId))return;
if(!groups.has(r.targetId))groups.set(r.targetId,
[]);
groups.get(r.targetId).push(r)}
);
const out=[];
for(const [cid,
events0] of groups){
const events=[...events0].sort((a,
b)=>a.started.epoch-b.started.epoch);
let left=0,
best=null;
const qualifyingDays=new Set();
for(let right=0;
right<events.length;
right++){
while(events[right].started.epoch-events[left].started.epoch>s.clientClusterWindowMinutes*60000)left++;
const slice=events.slice(left,
right+1),
emps=new Set(slice.map(employeeKey).filter(Boolean)),
teams=new Set(slice.map(r=>r.employeeTeam).filter(hasValue)),
exp=new Set(slice.map(r=>r.expertise).filter(hasValue));
const candidate={
count:slice.length,
emps:emps.size,
teams:teams.size,
exp:exp.size,
start:slice[0].started,
end:slice.at(-1).started,
rows:slice}
;
const qualifies=candidate.emps>=s.clientClusterEmployeeThreshold||
candidate.teams>=s.clientClusterTeamThreshold;
if(qualifies)qualifyingDays.add(candidate.end.dateKey);
if(qualifies&&(!best||
candidate.emps>best.emps||
(candidate.emps===best.emps&&candidate.teams>best.teams)||
(candidate.emps===best.emps&&candidate.teams===best.teams&&candidate.count>best.count)))best=candidate}
if(best&&(best.emps>=s.clientClusterEmployeeThreshold||
best.teams>=s.clientClusterTeamThreshold)){
out.push({
Cliënt:mostCommon(best.rows.map(r=>r.targetName))||
cid,
Cliëntnummer:cid,
'Escalaties in venster':best.count,
'Unieke medewerkers':best.emps,
'Unieke teams':best.teams,
'Unieke deskundigheden':best.exp,
'Minimum medewerkers':s.clientClusterEmployeeThreshold,
'Minimum teams':s.clientClusterTeamThreshold,
'Selectiereden':[best.emps>=s.clientClusterEmployeeThreshold?'Medewerkerdrempel':'',
best.teams>=s.clientClusterTeamThreshold?'Teamdrempel':''].filter(Boolean).join(' en '),
'Dagen met patroon':qualifyingDays.size,
'Verstreken (sec.)':(best.end.epoch-best.start.epoch)/1000,
'Venster (min.)':s.clientClusterWindowMinutes,
'Start venster':best.start.display,
'Einde venster':best.end.display,
__rows:best.rows}
)}
}
return out.sort((a,
b)=>b['Unieke medewerkers']-a['Unieke medewerkers']||
b['Unieke teams']-a['Unieke teams']||
b['Escalaties in venster']-a['Escalaties in venster'])}
"""


@pytest.fixture
def page():
    with sync_playwright() as playwright:
        browser = launch_browser(playwright)
        page = browser.new_page(accept_downloads=True)
        navigate(page, ROOT / "escalatielog-audit-webui.html")
        page.evaluate(
            "() => {"
            + REFERENCES
            + "Object.assign(window,{referencePeers,referenceBursts,referenceClusters});}"
        )
        yield page
        browser.close()


def test_windows__match_reference_search_and_exact_source_order(page) -> None:
    """Compare rolling counters with a source-slicing reference for windows and days."""
    result = page.evaluate(
        """() => {
          let seed=64;
          const rand=n=>{seed=(Math.imul(seed,1664525)+1013904223)>>>0;return seed%n;};
          const serialize=rows=>rows.map(r=>({...r,key:r.__key,
            __rows:r.__rows.map(x=>x.sourceRow)}));
          for(let run=0;run<80;run++){
            const rows=Array.from({length:run===0?0:180},(_,i)=>({
              sourceRow:i+2,userName:i%7===0?'':`Fictief ${i%5}`,
              employeeNumber:i%7===0?'':`E${rand(5)}`,loginName:'',
              employeeTeam:['','-','A','B','C'][rand(5)],
              expertise:['','-','Zorg','Overig'][rand(4)],
              targetType:rand(4)?'Cliënt':'Locatie',targetId:['','-','C1','C2'][rand(4)],
              targetName:'Fictief doel',
              started:i%19===0?null:parseDate(`2026-05-04T08:${String(rand(60)).padStart(2,'0')}:00`)
            }));
            const s={...DEFAULT_SETTINGS,burstWindowMinutes:1+rand(30),
              burstThreshold:1+rand(12),clientClusterWindowMinutes:1+rand(30),
              clientClusterEmployeeThreshold:1+rand(6),clientClusterTeamThreshold:1+rand(4)};
            for(const [actual,reference] of [[burstAnalysis,referenceBursts],
                [clientClusterAnalysis,referenceClusters]]){
              const a=serialize(actual(rows,s)),b=serialize(reference(rows,s));
              if(JSON.stringify(a)!==JSON.stringify(b))return {run,actual:a,expected:b};
            }
          }
          return null;
        }"""
    )
    assert result is None


@pytest.mark.parametrize("size", [0, 1, 2, 3, 4, 7, 12, 25])
@pytest.mark.parametrize("minimum", [1, 2, 4])
def test_peers__match_reference_distributions_context_and_evidence(page, size, minimum) -> None:
    """Self-exclusion, tied quartiles, undated peers and independent contexts match a reference."""
    result = page.evaluate(
        """({size,minimum}) => {
          const employees=Array.from({length:size},(_,i)=>{const e=bindEmployeeKey({
            Medewerker:`Fictief ${i}`,Medewerkernummer:`E${i}`,Gebruikersnaam:`u${i}`,
            Team:['A','B','A||B'][i%3],Deskundigheid:['Zorg','Overig','B||Zorg'][Math.floor(i/3)%3],
            Escalaties:[1,2,2,4,6][i%5],'Unieke cliënten':i%4},`E${i}`);
            Object.defineProperty(e,'__activeDayRate',{value:i%6?e.Escalaties/(1+i%3):null});
            return e;});
          const rows=employees.flatMap((e,i)=>[{
            employeeNumber:e.__key,employeeTeam:e.Team,expertise:e.Deskundigheid},
            {employeeNumber:e.__key,employeeTeam:i%7===6?'Ander team':e.Team,
              expertise:i%5===4?'':e.Deskundigheid}]);
          const s={...DEFAULT_SETTINGS,peerGroupMinSize:minimum};
          const actual=peerAnalysis(employees,rows,s);
          const expected=referencePeers(employees,rows,s);
          return {actual:expected.map(({key,stats})=>{
              const row=actual.find(x=>x.__key===key);
              return {key,peerKeys:row.__peerKeys,stats:Object.fromEntries(
                Object.keys(stats).map(col=>[col,row[col]]))};
            }),expected};
        }""",
        {"size": size, "minimum": minimum},
    )
    assert result["actual"] == result["expected"]


def test_priority__computed_once_and_reused_for_render_and_report(page) -> None:
    """Sorting, screen and report reuse one priority decision per attention item."""
    page.locator("#fileInput").set_input_files(STANDARD_FIXTURE)
    # The fixture from the existing upload flow is read by the regular analysis.
    page.locator("#analyzeBtn").click()
    page.wait_for_selector("#workspace.show")
    result = page.evaluate(
        """() => {
          const original=priorityDecision;let calls=0;
          priorityDecision=row=>{calls++;return original(row);};
          const r=analyze(state.rawRows,{...DEFAULT_SETTINGS});state.result=r;
          const afterAnalyze=calls;
          render();exportReport();
          const afterExports=calls;
          const levels=r.attention.map(row=>attentionPriority(row));
          const explanations=r.attention.every(row=>
            JSON.stringify(row.__explanation.priority)===JSON.stringify(original(row)));
          const again=analyze(state.rawRows,{...DEFAULT_SETTINGS,signalNight:false});
          priorityDecision=original;
          return {afterAnalyze,afterExports,count:r.attention.length,explanations,
            allCached:levels.every((level,i)=>level===r.attention[i].__explanation.priority.level),
            rerun:calls-afterExports,rerunCount:again.attention.length};
        }"""
    )
    assert result["afterAnalyze"] == result["count"] == 1790
    assert result["afterExports"] == result["afterAnalyze"]
    assert result["explanations"] and result["allCached"]
    assert result["rerun"] == result["rerunCount"]


def test_peer_daily_intensity__uses_only_dated_rows_and_keeps_contexts_independent(page) -> None:
    result = page.evaluate(
        """() => {
          const start=parseDate('2026-04-04T08:00:00');
          const next=parseDate('2026-04-05T08:00:00');
          const rows=[];
          const add=(id,team,role,dates)=>{
            for(const started of dates)rows.push({
              employeeNumber:id,userName:id,employeeTeam:team,expertise:role,
              started,signals:[],reEscalationMinutes:null
            });
          };
          add('A','A-team','-', [start, start, next, null]);
          add('B','A-team','Zorg',[start, next]);
          add('C','A-team','Zorg',[start, start, start]);
          add('D','A-team','Zorg',[null]);
          add('E','A-team','Zorg',[start]);
          add('E','B-team','Zorg',[next]);
          const s={...DEFAULT_SETTINGS,peerGroupMinSize:2};
          const employees=aggregateEmployees(rows,s);
          const peers=peerAnalysis(employees,rows,s);
          const a=peers.find(x=>x.__key==='A'),e=peers.find(x=>x.__key==='E');
          const d=peers.find(x=>x.__key==='D');
          return {
            a:[a.Escalaties,a[PEER_DAY_RATE],a['Team peers'],a['Team peers met actieve dagen'],
              a['Teammediaan per actieve dag'],a['Q1 tot Q3 per actieve dag / team'],
              a['Ratio per actieve dag / team'],a['Ratio per actieve dag / deskundigheid']],
            e:[e['Ratio per actieve dag / team'],e['Ratio per actieve dag / deskundigheid'],
              e['Ratio volume / team+deskundigheid']],
            d:[d[PEER_DAY_RATE],d['Ratio per actieve dag / team'],
              d.__ratioMissing['Ratio per actieve dag / team']]
          };
        }"""
    )
    assert result == {
        "a": [4, 1.5, 3, 2, 2, "1,5 tot 2,5", 0.75, ""],
        "e": ["", 0.5, ""],
        "d": ["", "", "Geen actieve dagen"],
    }
