var pointerId = null;
el.addEventListener("pointerdown", function (e) {
  pointerId = e.pointerId;
  el.setPointerCapture(pointerId);
});
el.addEventListener("pointerup", function () {
  pointerId = null;
});
