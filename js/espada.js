/* Carta del MAMBO: sobre lacrado que se abre y deja leer la carta. Sale tras la introducción
   (con «Entrar a la Quinta») y se puede releer desde la guía (con «Volver a la casa»). */
function showCarta(onClose){
  const c = $("carta"), go = $("cartaGo"), previo = document.activeElement;
  $("cartaBody").innerHTML = String(ESPADA.carta || "").split(/\n\n+/).map(p => `<p>${esc(p)}</p>`).join("");
  $("cartaSig").textContent = ESPADA.remitente || "";
  go.textContent = onClose ? "Entrar a la Quinta" : "Volver a la casa";
  c.classList.remove("open"); c.hidden = false;
  const abrir = () => { c.classList.add("open"); go.focus({preventScroll:true}); };
  if (REDUCIR) abrir(); else { void c.offsetWidth; setTimeout(abrir, 700); }
  const cerrar = () => {
    c.hidden = true; document.removeEventListener("keydown", tecla, true);
    if (onClose) onClose(); else if (previo && previo.focus) previo.focus({preventScroll:true});
  };
  const tecla = e => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); cerrar(); }
    else if (e.key === "Tab") { e.preventDefault(); go.focus(); } // único control: el foco no sale del diálogo
  };
  document.addEventListener("keydown", tecla, true);
  go.onclick = cerrar;
}

/* La espada de Bolívar: marca extra de la capa UV. No cuenta entre las 10 evidencias. */
const espadaVisible = () => S.found.length >= ESPADA_AT;
const enlaceValido = () => /^https:\/\//.test(ESPADA.enlace || "") ? ESPADA.enlace : "";
function openEspada(){
  S.espada = true; revealSound(); syncMarks();
  const sig = esc(ESPADA["siguiente-museo"] || "");
  openCard(`<div class="head"><span class="big">✦</span><div class="head-txt"><span class="kicker">Algo que siempre estuvo ahí</span><span class="room-name">Quinta de Bolívar</span></div></div>
    <h2>${esc(ESPADA.titulo || "")}</h2>
    <p>${esc(ESPADA.descripcion || "")}</p>
    ${ESPADA.imgs.length ? gallery(ESPADA.imgs, "La espada de Bolívar") : ""}
    <div class="espada-btns">${enlaceValido() ? `<button class="btn gold" type="button" id="sendSword">Enviar la espada a ${sig}</button>` : ""}<button class="btn" type="button" id="keepLooking">Seguir investigando</button></div>`, "secret", ESPADA.c);
  $("keepLooking").onclick = closeCard;
  if ($("sendSword")) $("sendSword").onclick = enviarEspada;
}

/* La carta se dobla, entra al sobre, cae el lacre y el sobre sale volando; luego se abre el otro museo.
   Las fases son clases de #envio (ver espada.css). */
let enviando = false;
function enviarEspada(){
  const url = enlaceValido();
  if (enviando || !url) return;
  enviando = true;
  const e = $("envio"), fase = (c, ms) => setTimeout(() => e.classList.add(c), ms);
  $("envioPara").textContent = ESPADA["siguiente-museo"] || "";
  e.hidden = false; void e.offsetWidth;
  if (REDUCIR) { e.classList.add("fade"); setTimeout(() => location.assign(url), 600); return; }
  buzzSound(); fase("fold", 100); fase("seal", 1200); fase("fly", 2200);
  setTimeout(unlockSound, 1350);
  setTimeout(() => location.assign(url), 3100);
}

/* Al volver con «atrás» la página puede restaurarse de la caché con el envío a medias: se deshace. */
addEventListener("pageshow", e => {
  if (!e.persisted) return;
  enviando = false; $("envio").hidden = true; $("envio").className = "envio";
});
