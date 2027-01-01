// El navegador conserva el desplazamiento vertical y el zoom con dos dedos.
export function deslizar(zona: HTMLElement, mover: (paso: number) => void,
  tocar?: (posicion: number) => void, contacto?: (activo: boolean) => void) {
  let inicio: {id: number, x: number, y: number} | undefined;
  function cancelar() {
    if (!inicio) return;
    inicio = undefined;
    contacto?.(false);
  }
  zona.addEventListener('pointerdown', e => {
    if (!e.isPrimary) return cancelar();
    if (e.button !== 0 || (e.target as Element).closest('a,button,input,select')) return;
    inicio = {id: e.pointerId, x: e.clientX, y: e.clientY};
    zona.setPointerCapture(e.pointerId);
    contacto?.(true);
  });
  zona.addEventListener('lostpointercapture', cancelar);
  zona.addEventListener('pointercancel', cancelar);
  zona.addEventListener('pointerup', e => {
    if (!inicio || inicio.id !== e.pointerId) return;
    const dx = e.clientX - inicio.x, dy = e.clientY - inicio.y;
    cancelar();
    if (Math.abs(dx) >= 32 && Math.abs(dx) > Math.abs(dy) * 1.3) {
      mover(dx < 0 ? 1 : -1);
    } else if (tocar && Math.hypot(dx, dy) < 8) {
      const r = zona.getBoundingClientRect();
      tocar((e.clientX - r.left) / r.width);
    }
  });
  zona.addEventListener('keydown', e => {
    if (e.target !== zona || e.altKey || e.ctrlKey || e.metaKey) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') {
      e.preventDefault();
      mover(e.key === 'ArrowRight' ? 1 : -1);
    }
  });
}
