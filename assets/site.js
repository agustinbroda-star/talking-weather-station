"use strict";
const $ = (selector) => document.querySelector(selector);
const all = (selector) => document.querySelectorAll(selector);
const player = $(".player"), audio = $("audio"), play = $(".playbtn");
const seek = $(".soundline input");
const playAll = $("#playall"), mute = $(".mutebtn"), warning = $(".warning");
let current = 0, playlist = false, pending = 0;
const clock = t => '0:' + String(Math.round(t)).padStart(2,"0");
function setLength(){seek.max = samples[current].secs;}
function update(){
  const length = audio.duration || samples[current].secs;
  const p = audio.currentTime || 0;
  seek.value = p;
  seek.setAttribute("aria-valuetext",clock(p)+" of "+clock(length));
  $(".player time").textContent = clock(p)+" / "+clock(length);
  seek.style.setProperty("--played", Math.min(p/length,1)*100+"%");
  const running = !audio.paused && !audio.ended;
  player.classList.toggle("playing",running);
  play.setAttribute("aria-label",running?"Pause reading":"Play recorded reading");
  $(".soundname").textContent = running ? "Playing" : "Hear reading";
}
function setPlaylist(active){
  playlist = active;
  clearTimeout(pending);
  if(playAll){
    playAll.querySelector('span').textContent = active ? "Stop replay" : "Play all six";
    playAll.querySelector('svg').innerHTML = active ? '<rect x="5" y="5" width="14" height="14" rx="2" fill="currentColor"/>' : '<path d="M6 4.5Q6 3.2 7.4 4L20 11.2Q21.3 12 20 12.8L7.4 20Q6 20.8 6 19.5Z" stroke="none" fill="currentColor"/>';
  }
}
function stopAudio(){
  setPlaylist(false);
  audio.pause();
}
async function start(){
  all("video").forEach(v=>v.pause());
  warning.hidden=true;
  try{await audio.play();}
  catch(e){
    if(e.name==="AbortError") return;
    setPlaylist(false);
    warning.textContent="Playback didn’t start. Press play or open the audio clip.";
    const link=document.createElement("a");
    link.textContent=" Open MP3"; link.href=audio.src; link.style.textDecoration="underline";
    warning.append(link);warning.hidden=false;
  }
}
function select(i){
  current=i;
  const r=samples[i];
  audio.pause();
  audio.src="assets/voice"+(i+1)+".mp3";
  audio.load();
  const img=$(".frame img");
  img.src="assets/"+r.img;
  img.alt="Reading "+(i+1)+". OLED showing "+r.t+" °C, "+r.h+"% and "+r.p+" hPa.";
  $(".origin span").textContent=r.src+" · "+r.at;
  all("[data-value]").forEach(el=>el.textContent=r[el.dataset.value]);
  all("[data-pick]").forEach(btn=>btn.setAttribute("aria-pressed",String(+btn.dataset.pick===i)));
  setLength();update();warning.hidden=true;
}
if(playAll){
  select(0);
  all("[data-pick]").forEach(btn=>{
    const tr=btn.closest("tr");
    (tr||btn).addEventListener("click",()=>{
      const running=!audio.paused;
      setPlaylist(false);select(+btn.dataset.pick);
      if(tr){$(".demo").scrollIntoView({block:"center"});play.focus({preventScroll:true});}
      if(running) start();
    });
  });
  playAll.addEventListener("click",()=>{
    if(playlist){stopAudio();audio.currentTime=0;update();return;}
    select(0);setPlaylist(true);start();
  });
} else {setLength();update();}
play.addEventListener("click",()=>{
  setPlaylist(false);
  if(audio.paused){if(audio.ended) audio.currentTime=0; start();}
  else audio.pause();
});
audio.addEventListener("ended",()=>{
  if(playlist && current+1<samples.length){
    pending=setTimeout(()=>{select(current+1);start();},500);
  } else setPlaylist(false);
});
["play","pause","timeupdate","loadedmetadata","ended"].forEach(event=>audio.addEventListener(event,update));
seek.addEventListener("input",()=>{audio.currentTime=Number(seek.value);update();});
mute.addEventListener("click",()=>{
  audio.muted=!audio.muted;
  mute.setAttribute("aria-label",audio.muted?"Unmute audio":"Mute audio");
  player.classList.toggle("muted",audio.muted);
});
all("video").forEach(video=>video.addEventListener("play",()=>{
  stopAudio();all("video").forEach(v=>{if(v!==video)v.pause();});
}));
player.classList.add("loaded");
all("[data-open]").forEach(b=>b.addEventListener("click",()=>$("#"+b.dataset.open).showModal()));
all("[data-close]").forEach(b=>b.addEventListener("click",()=>b.closest("dialog").close()));
all("dialog").forEach(d=>d.addEventListener("click",e=>{if(e.target===d)d.close();}));
all("[data-image]").forEach(btn=>btn.addEventListener("click",()=>{
  const img=btn.querySelector("img"),big=$("#zoom img");
  big.src=img.src;big.alt=img.alt;$("#zoom").showModal();
}));
$(".copybtn")?.addEventListener("click",async()=>{
  const block=$("#source code"),btn=$(".copybtn span");
  try{
    await navigator.clipboard.writeText(block.textContent);
    btn.textContent="Copied";
  }catch(e){
    const range=document.createRange();
    range.selectNodeContents(block);
    const sel=window.getSelection();
    sel.removeAllRanges();sel.addRange(range);btn.textContent="Selected";
  }
  setTimeout(()=>btn.textContent="Copy code",2200);
});

// On a GitHub Pages project URL, link directly back to that repository.
// In a local copy or the private preview, keep setup in the code dialog.
const pages = location.hostname.match(/^([a-z0-9-]+)\.github\.io$/i);
if(pages){
  const name = location.pathname.split("/")[1];
  const repo = name && !name.endsWith(".html") ? name : location.hostname;
  const link = document.getElementById("github");
  link.href = "https://github.com/" + pages[1] + "/" + encodeURIComponent(repo);
  link.hidden = false;
} else if (location.protocol === "file:" || location.hostname.endsWith(".chatgpt.site") || location.hostname === "127.0.0.1"){
  document.getElementById("setup").hidden = false;
}
