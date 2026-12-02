/* Carta del MAMBO: sobre lacrado que se abre y deja leer la carta. Sale tras la introducción
   (con «Entrar a la Quinta») y se puede releer desde la guía (con «Volver a la casa»). */
function showCarta(onClose, c = {}){
  const el = $("carta"), go = $("cartaGo"), alt = $("cartaAlt"), previo = document.activeElement;
  if (!el.hidden) return;
  c = {titulo:"DE VUELTA A CASA", sello:"MAMBO", leyenda:"MUSEO DE ARTE MODERNO DE BOGOTÁ", cuerpo:ESPADA.carta, firma:ESPADA.remitente, ...c};
  $("cartaTitle").textContent = c.titulo; $("cartaSelloS").textContent = c.leyenda;
  $("cartaSelloB").textContent = c.sello; $("cartaSelloB").classList.toggle("largo", c.sello.length > 8);
  $("cartaBody").innerHTML = String(c.cuerpo || "").split(/\n\n+/).map(p => `<p>${esc(p)}</p>`).join("");
  $("cartaSig").textContent = c.firma || "";
  go.textContent = c.go || (onClose ? "Entrar a la Quinta" : "Volver a la casa");
  alt.textContent = c.alt || ""; alt.hidden = !c.alt;
  el.classList.remove("open"); el.hidden = false;
  const abrir = () => { el.classList.add("open"); go.focus({preventScroll:true}); el.scrollTop = 0; };
  if (REDUCIR) abrir(); else { void el.offsetWidth; setTimeout(abrir, 700); }
  const cerrar = () => {
    el.hidden = true; document.removeEventListener("keydown", tecla, true);
    if (onClose) onClose(); else if (previo && previo.focus) previo.focus({preventScroll:true});
  };
  const tecla = e => {
    if (e.key === "Escape") { e.preventDefault(); e.stopPropagation(); cerrar(); }
    else if (e.key === "Tab") { e.preventDefault(); (!alt.hidden && document.activeElement === go ? alt : go).focus(); } // el foco no sale del diálogo
  };
  document.addEventListener("keydown", tecla, true);
  go.onclick = () => { cerrar(); if (c.ok) c.ok(); };
  alt.onclick = cerrar;
}

/* Carta de traslado: se lee antes de enviarla; «Trasladar» lanza la animación, «Volver» o Escape cierran sin enviar. */
const notificar = () => showCarta(null, {titulo:"TRASLADO POR SEGURIDAD", sello:"QUINTA DE BOLÍVAR", leyenda:"MUSEO CASA",
  cuerpo:ESPADA.notificacion, firma:"Custodios de la Quinta de Bolívar", go:"Trasladar al Museo del Roble", alt:"Volver", ok:enviarEspada});

/* La espada de Bolívar: marca extra de la capa UV. No cuenta entre las 10 evidencias. */
const espadaVisible = () => S.found.length >= ESPADA_AT;
const enlaceValido = () => /^https:\/\//.test(ESPADA.enlace || "") ? ESPADA.enlace : "";
function openEspada(){
  S.espada = true; revealSound(); syncMarks();
  openCard(`<div class="head"><span class="big">✦</span><div class="head-txt"><span class="kicker">Algo que siempre estuvo ahí</span><span class="room-name">Quinta de Bolívar</span></div></div>
    <h2>${esc(ESPADA.titulo || "")}</h2>
    <p>${esc(ESPADA.descripcion || "")}</p>
    ${ESPADA.imgs.length ? gallery(ESPADA.imgs, "La espada de Bolívar") : ""}
    <div class="espada-btns">${enlaceValido() ? `<button class="btn gold" type="button" id="sendSword">Trasladar la espada</button>` : ""}<button class="btn" type="button" id="keepLooking">Seguir investigando</button></div>`, "secret", ESPADA.c);
  $("keepLooking").onclick = closeCard;
  if ($("sendSword")) $("sendSword").onclick = notificar;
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
