import { Sequencer, WorkletSynthesizer } from "spessasynth_lib";
import "./style.css";

const $ = (id) => document.getElementById(id);
const status = (message) => { $("engineStatus").textContent = message; };
const DEFAULT_SOUNDFONT_URL = "https://raw.githubusercontent.com/spessasus/SpessaSynth/master/soundfonts/GeneralUserGS.sf3";
const gmNames = [
"بيانو كبير","بيانو ساطع","بيانو كهربائي 1","بيانو كهربائي 2","هارپسیکورد","كلافينيت","سيلستا","غلوكنشبيل",
"صندوق موسيقي","فيبرافون","ماريمبا","زيلوفون","أجراس أنبوبية","دولسيمر","أورغن هاموند","أورغن بير",
"أكورديون","هارمونيكا","أكورديون تانغو","غيتار نايلون","غيتار فولاذي","غيتار جاز","غيتار نظيف","غيتار مكتوم",
"غيتار مشوّه","هارمونيكس غيتار","باص أكوستيك","باص إصبع","باص ريشة","باص فريتلس","باص slap 1","باص slap 2",
"كمان","فيولا","تشيلو","كونترباص","تريمولو سترينغز","بيتزكاتو","هارب","تيمباني",
"سترينغز 1","سترينغز 2","سينث سترينغز 1","سينث سترينغز 2","كورال آه","كورال أوه","صوت سينث","أوركسترا هيت",
"بوق","ترومبون","توبا","بوق مكتوم","هورن فرنسي","براس سيكشن","سينث براس 1","سينث براس 2",
"ساكس سوبرانو","ساكس ألتو","ساكس تنور","ساكس باريتون","أوبوا","هورن إنجليزي","باسون","كلارينيت",
"بيكولو","فلوت","ريكوردر","بان فلوت","زجاجة","شاكوهاتشي","صفارة","أوكارينا",
"موج رصاصي","موج سن المنشار","كاليوپ","تشيف","شارانغ","صوت","خامس","باس+رصاصي",
"نيو إيدج","دافئ","بوليسينث","كورال","قوس زجاجي","معدني","هالو","مسح",
"مطر","موسيقى تصويرية","كريستال","جو","سطوع","غوبلن","إيكو","خيال علمي",
"سيتار","بانجو","شاميسن","كوتو","كاليمبا","مزمار القربة","كمان شعبي","شاناي",
"جرس","أغورا","ستيل درام","بلوك خشبي","تايكو","توميلوك","سينث درام","صنج عكسي",
"فريت نويز","بريث نويز","سي شور","بيرد","تيليفون","هليكوبتر","تصفيق","طلقة"
];
let audioContext, synth, sequencer, midiBuffer, fontBuffer, tick;
const gm = $("instrument");
gmNames.forEach((name, index) => { const option=document.createElement("option"); option.value=index; option.textContent=`${String(index+1).padStart(3,"0")} · ${name}`; gm.append(option); });
function formatTime(seconds) { if (!Number.isFinite(seconds)) return "00:00"; const n=Math.max(0,Math.floor(seconds)); return `${String(Math.floor(n/60)).padStart(2,"0")}:${String(n%60).padStart(2,"0")}`; }
function updateControls() {
  const ready=Boolean(synth && sequencer && midiBuffer);
  $("playBtn").disabled=!ready; $("pauseBtn").disabled=!ready; $("stopBtn").disabled=!ready;
  $("seek").disabled=!ready; gm.disabled=!Boolean(synth); $("applyInstrument").disabled=!Boolean(synth);
}
async function ensureSynth() {
  if (synth) return;
  status("تهيئة محرك الصوت…");
  audioContext = new AudioContext();
  await audioContext.audioWorklet.addModule(new URL("../spessasynth_processor.min.js", import.meta.url));
  synth = new WorkletSynthesizer(audioContext);
  synth.connect(audioContext.destination);
  await synth.isReady;
}
async function loadSoundFontBuffer(buffer, name) {
  await ensureSynth();
  status("تحميل بنك الأصوات إلى محرك العزف…");
  fontBuffer = buffer;
  await synth.soundBankManager.addSoundBank(fontBuffer, name);
  await synth.isReady;
  $("fontName").textContent = name;
  status(`تم تجهيز بنك الأصوات: ${name}. يمكنك الآن تحميل MIDI أو تجربة المفاتيح.`);
  updateControls();
}
async function loadSoundFont(file) {
  await loadSoundFontBuffer(await file.arrayBuffer(), file.name);
}
async function loadDefaultSoundFont() {
  const button = $("defaultFontBtn");
  button.disabled = true;
  $("defaultFontStatus").textContent = "جارٍ جلب بنك الأصوات (حوالي 8.4 MB)…";
  try {
    const response = await fetch(DEFAULT_SOUNDFONT_URL);
    if (!response.ok) throw new Error(`تعذر تنزيل البنك (HTTP ${response.status})`);
    const buffer = await response.arrayBuffer();
    await loadSoundFontBuffer(buffer, "GeneralUser GS · SF3");
    $("defaultFontStatus").textContent = "تم تجهيز البنك بنجاح. لم تحتج إلى تحميله يدويًا.";
  } catch (error) {
    $("defaultFontStatus").textContent = `فشل التحميل التلقائي: ${error.message}. جرّب فتح صفحة SpessaSynth الرسمية أو تحميل بنك آخر.`;
    status("لم يكتمل تحميل بنك الأصوات. تحقق من اتصال الإنترنت ثم أعد المحاولة.");
    console.error(error);
  } finally {
    button.disabled = false;
  }
}
async function loadMidi(file) {
  midiBuffer = await file.arrayBuffer();
  if (!synth) throw new Error("اضغط «تحميل وتجهيز الأصوات تلقائيًا» أولًا.");
  if (sequencer) sequencer.pause();
  sequencer = new Sequencer(synth);
  sequencer.autoNextSong = false;
  sequencer.loadNewSongList([{ binary: midiBuffer, fileName: file.name }]);
  $("midiName").textContent=file.name;
  $("trackTitle").textContent=file.name;
  $("trackInfo").textContent="تم تحميل MIDI · جاهز للتشغيل";
  $("duration").textContent="--:--";
  $("seek").value=0;
  updateControls();
  status("ملف MIDI جاهز. اضغط تشغيل للاستماع.");
}
$("defaultFontBtn").addEventListener("click", loadDefaultSoundFont);
$("soundFont").addEventListener("change", async (event) => {
  const file=event.target.files?.[0]; if (!file) return;
  try { await loadSoundFont(file); } catch (error) { status(`تعذر تحميل بنك الأصوات: ${error.message}`); console.error(error); }
});
$("midiFile").addEventListener("change", async (event) => {
  const file=event.target.files?.[0]; if (!file) return;
  try { await loadMidi(file); } catch (error) { status(`تعذر تحميل MIDI: ${error.message}`); console.error(error); }
});
$("playBtn").addEventListener("click", async () => {
  try { await audioContext.resume(); sequencer.play(); $("liveDot").classList.add("playing"); status("التشغيل جارٍ."); }
  catch(error) { status(`خطأ تشغيل: ${error.message}`); }
});
$("pauseBtn").addEventListener("click", () => { sequencer?.pause(); $("liveDot").classList.remove("playing"); status("تم الإيقاف المؤقت."); });
$("stopBtn").addEventListener("click", () => { if (!sequencer) return; sequencer.pause(); sequencer.currentTime=0; $("seek").value=0; $("elapsed").textContent="00:00"; $("liveDot").classList.remove("playing"); });
$("seek").addEventListener("input", () => { if (sequencer?.duration) sequencer.currentTime=(Number($("seek").value)/1000)*sequencer.duration; });
$("applyInstrument").addEventListener("click", () => { if (!synth) return; synth.programChange(0, Number(gm.value)); status(`تم اختيار ${gm.options[gm.selectedIndex].text} للقناة الأولى للاختبار.`); });
const keyboardNotes=[60,62,64,65,67,69,71,72,74,76,77,79,81,83,84];
const black=new Set([1,3,6,8,10]);
keyboardNotes.forEach(note=>{
  const key=document.createElement("button"); key.className=`key ${black.has(note%12)?"black":""}`; key.type="button"; key.title=`MIDI ${note}`; key.textContent=["دو","ري","مي","فا","صول","لا","سي"][note%12===0?0:([2,4,5,7,9,11].includes(note%12)?[2,4,5,7,9,11].indexOf(note%12)+1:0)]||"";
  const start=async()=>{ if(!synth)return; await audioContext.resume(); synth.noteOn(0,note,105); };
  const end=()=>{ if(synth)synth.noteOff(0,note); };
  key.addEventListener("pointerdown",start); key.addEventListener("pointerup",end); key.addEventListener("pointerleave",end); key.addEventListener("pointercancel",end); $("keyboard").append(key);
});
tick=setInterval(()=>{
  if(!sequencer)return;
  const duration=sequencer.duration||0, current=sequencer.currentTime||0;
  if(duration>0){ $("seek").value=String(Math.min(1000,Math.round(current/duration*1000))); $("elapsed").textContent=formatTime(current); $("duration").textContent=formatTime(duration); }
  if(sequencer.paused)$("liveDot").classList.remove("playing");
},150);
window.addEventListener("beforeunload",()=>{clearInterval(tick);sequencer?.pause();synth?.destroy();});
status("اضغط «تحميل وتجهيز الأصوات تلقائيًا» للبدء ببنك GeneralUser GS الجاهز.");


// Optional local neural-instrument backend (LiveSynth). The browser never sends
// MIDI/reference audio to a third-party server; the URL defaults to loopback.
let aiConnected = false;
let aiObjectUrl = null;
const aiBase = () => $("aiApiUrl").value.trim().replace(/\\/+$/, "");
function updateAiButton() { $("aiRenderBtn").disabled = !(aiConnected && midiBuffer); }
$("aiConnectBtn").addEventListener("click", async () => {
  aiConnected = false;
  $("aiPreset").disabled = true;
  $("aiRenderBtn").disabled = true;
  $("aiStatus").textContent = "جارٍ الاتصال بالخدمة وتحميل قائمة خامات النموذج… قد يستغرق التحميل الأول بعض الوقت.";
  $("aiConnectBtn").disabled = true;
  try {
    const healthResponse = await fetch(`${aiBase()}/api/health`);
    if (!healthResponse.ok) throw new Error(`HTTP ${healthResponse.status}`);
    const health = await healthResponse.json();
    const presetsResponse = await fetch(`${aiBase()}/api/presets`);
    if (!presetsResponse.ok) {
      const detail = await presetsResponse.json().catch(() => ({}));
      throw new Error(detail.detail || `HTTP ${presetsResponse.status}`);
    }
    const data = await presetsResponse.json();
    $("aiPreset").replaceChildren();
    data.presets.forEach(name => {
      const option = document.createElement("option");
      option.value = name; option.textContent = name.replaceAll("_", " ");
      $("aiPreset").append(option);
    });
    $("aiPreset").disabled = false;
    aiConnected = true;
    $("aiDevice").textContent = `الجهاز: ${data.device || health.device || "محلي"}`;
    $("aiStatus").textContent = `تم الاتصال. النموذج جاهز، ويوجد ${data.presets.length} خامة صوتية.`;
    updateAiButton();
  } catch (error) {
    $("aiStatus").textContent = `تعذر الاتصال: ${error.message}. شغّل خدمة LiveSynth على الكمبيوتر ثم أعد الفحص.`;
    console.error(error);
  } finally { $("aiConnectBtn").disabled = false; }
});
$("aiRenderBtn").addEventListener("click", async () => {
  if (!midiBuffer || !aiConnected) return;
  const prompt = $("aiPrompt").value.trim();
  const preset = $("aiPreset").value;
  const reference = $("aiReference").files?.[0];
  if (!prompt && !reference && !preset) { $("aiStatus").textContent = "اكتب وصفًا أو اختر خامة أو ارفع تسجيلًا مرجعيًا."; return; }
  const form = new FormData();
  form.append("midi", new Blob([midiBuffer], {type:"audio/midi"}), "maqam-stream.mid");
  if (prompt) form.append("prompt", prompt);
  else if (reference) form.append("reference", reference);
  else form.append("preset", preset);
  $("aiRenderBtn").disabled = true;
  $("aiStatus").textContent = "النموذج يولّد الصوت الآن… قد يستغرق ذلك حسب طول MIDI وقوة الجهاز.";
  try {
    const response = await fetch(`${aiBase()}/api/render`, {method:"POST", body:form});
    if (!response.ok) {
      const detail = await response.json().catch(() => ({}));
      throw new Error(detail.detail || `HTTP ${response.status}`);
    }
    const blob = await response.blob();
    if (aiObjectUrl) URL.revokeObjectURL(aiObjectUrl);
    aiObjectUrl = URL.createObjectURL(blob);
    $("aiAudio").src = aiObjectUrl;
    $("aiDownload").href = aiObjectUrl;
    $("aiOutput").hidden = false;
    $("aiStatus").textContent = "اكتمل التوليد. استمع إلى WAV أو حمّله.";
    $("aiAudio").play().catch(() => {});
  } catch (error) {
    $("aiStatus").textContent = `فشل التوليد: ${error.message}`;
    console.error(error);
  } finally { updateAiButton(); }
});
const aiObserver = setInterval(updateAiButton, 500);
window.addEventListener("beforeunload", () => { clearInterval(aiObserver); if (aiObjectUrl) URL.revokeObjectURL(aiObjectUrl); });
