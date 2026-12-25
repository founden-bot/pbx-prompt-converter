import { encode, fileName, FORMATS, level, zip } from "./pbx-audio.js";
import { PBX_SYSTEMS } from "./systems-data.js";

const $ = (id) => document.getElementById(id);
const files = [];

for (const [id, f] of Object.entries(FORMATS)) {
  const li = document.createElement("li");
  const label = document.createElement("label");
  label.className = "kind";
  const input = document.createElement("input");
  input.type = "checkbox";
  input.name = "kind";
  input.value = id;
  input.checked = id === "wav-8khz-16bit" || id === "wav-8khz-ulaw";
  const span = document.createElement("span");
  span.textContent = f.label;
  const small = document.createElement("small");
  small.textContent = f.takes;
  label.append(input, span, small);
  li.append(label);
  $("kinds").append(li);
}

const selectedKinds = () => [...document.querySelectorAll('input[name="kind"]:checked')].map((x) => x.value);

function selectSingleFormat(formatId) {
  for (const box of document.querySelectorAll('input[name="kind"]')) {
    box.checked = box.value === formatId;
  }
  show();
  window.scrollTo({ top: 0, behavior: "smooth" });
}

function show() {
  const ul = $("files");
  ul.replaceChildren(
    ...files.map((f, i) => {
      const li = document.createElement("li");
      const what = document.createElement("span");
      what.textContent = `${f.name} (${f.seconds.toFixed(1)} s)`;
      const off = document.createElement("button");
      off.type = "button";
      off.className = "small";
      off.textContent = "Remove";
      off.setAttribute("aria-label", `Remove ${f.name}`);
      off.addEventListener("click", () => {
        files.splice(i, 1);
        show();
      });
      li.append(what, off);
      return li;
    })
  );
  const n = files.length * selectedKinds().length;
  $("save").disabled = !n;
  $("save").textContent = n > 1 ? `Save ${n} files as a ZIP` : "Save converted file";
}

$("kinds").addEventListener("change", show);

async function take(list) {
  const bad = [];
  $("say").textContent = "Reading audio...";
  for (const file of list) {
    try {
      const heard = await new OfflineAudioContext(1, 1, 48000).decodeAudioData(await file.arrayBuffer());
      const x = new Float32Array(heard.length);
      for (let c = 0; c < heard.numberOfChannels; c++) {
        const ch = heard.getChannelData(c);
        for (let i = 0; i < ch.length; i++) x[i] += ch[i] / heard.numberOfChannels;
      }
      let name = fileName(file.name);
      for (let n = 2; files.some((f) => f.name === name); n++) name = `${fileName(file.name)}-${n}`;
      files.push({ name, seconds: heard.duration, rate: heard.sampleRate, x });
    } catch {
      bad.push(file.name);
    }
  }
  $("say").textContent = bad.length ? `Could not decode: ${bad.join(", ")}.` : "";
  $("pick").value = "";
  show();
}

$("pick").addEventListener("change", (e) => take([...e.target.files]));
const drop = $("drop");
drop.addEventListener("dragover", (e) => {
  e.preventDefault();
  drop.classList.add("over");
});
drop.addEventListener("dragleave", () => drop.classList.remove("over"));
drop.addEventListener("drop", (e) => {
  e.preventDefault();
  drop.classList.remove("over");
  take([...e.dataTransfer.files]);
});

$("save").addEventListener("click", async () => {
  $("save").disabled = true;
  $("say").textContent = "Converting...";
  await new Promise((r) => setTimeout(r, 30));
  const kinds = selectedKinds();
  const made = [];
  for (const f of files) {
    const x = $("even").checked ? level(f.x, f.rate) : f.x;
    for (const k of kinds) {
      made.push({
        path: `${kinds.length > 1 ? `${k}/` : ""}${f.name}.${FORMATS[k].ending}`,
        bytes: encode(x, f.rate, k),
      });
    }
  }
  const one = made.length === 1;
  const blob = new Blob([one ? made[0].bytes : zip(made)], { type: one ? "application/octet-stream" : "application/zip" });
  const a = document.createElement("a");
  a.href = URL.createObjectURL(blob);
  a.download = one ? made[0].path : "pbx-phone-prompts.zip";
  a.click();
  setTimeout(() => URL.revokeObjectURL(a.href), 60000);
  $("say").textContent = one ? `Saved ${made[0].path}.` : `Saved ${made.length} files in pbx-phone-prompts.zip.`;
  show();
});

function renderSystems(query = "") {
  const q = query.trim().toLowerCase();
  const matched = q ? PBX_SYSTEMS.filter((s) => `${s.name} ${s.save} ${s.where}`.toLowerCase().includes(q)) : PBX_SYSTEMS;
  $("systems").replaceChildren(
    ...matched.map((s) => {
      const li = document.createElement("li");
      li.className = "sys-row";
      const top = document.createElement("div");
      top.className = "sys-top";
      const left = document.createElement("div");
      const nm = document.createElement("span");
      nm.className = "sys-name";
      nm.textContent = s.name;
      const fmt = document.createElement("span");
      fmt.className = "sys-fmt";
      fmt.style.marginLeft = "8px";
      fmt.textContent = s.limit ? `${s.save} (${s.limit})` : s.save;
      left.append(nm, fmt);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "small";
      btn.textContent = "Select format";
      btn.addEventListener("click", () => selectSingleFormat(s.formatId));
      top.append(left, btn);
      const where = document.createElement("p");
      where.className = "sys-note";
      where.textContent = `Menu upload: ${s.where}`;
      li.append(top, where);
      if (s.closed) {
        const cl = document.createElement("p");
        cl.className = "sys-note";
        cl.textContent = `Holiday schedule: ${s.closed}`;
        li.append(cl);
      }
      return li;
    })
  );
}

$("sys-search").addEventListener("input", (e) => renderSystems(e.target.value));
renderSystems();
show();
