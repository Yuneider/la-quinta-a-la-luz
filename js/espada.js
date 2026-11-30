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
