/* Heart-starter (AED) map on Nyttig info: Leaflet + OpenStreetMap tiles. */
(function () {
	var els = document.querySelectorAll('.aed-map');
	if (!els.length || !window.L) return;
	els.forEach(function (el) {
		var markers = [];
		try { markers = JSON.parse(el.getAttribute('data-markers') || '[]'); } catch (e) { return; }
		var map = L.map(el, { scrollWheelZoom: false });
		L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
			maxZoom: 19,
			attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
		}).addTo(map);
		var icon = L.divIcon({
			className: 'aed-marker',
			html: '<span><i class="ph-fill ph-heartbeat" aria-hidden="true"></i></span>',
			iconSize: [38, 38], iconAnchor: [19, 38], popupAnchor: [0, -34]
		});
		var pts = markers.map(function (m) {
			L.marker([m.lat, m.lng], { icon: icon, title: m.name, alt: 'Hjertestarter: ' + m.name })
				.addTo(map)
				.bindPopup('<strong>' + m.name + '</strong><br>' + m.addr);
			return [m.lat, m.lng];
		});
		var fit = function () { map.invalidateSize(); if (pts.length) map.fitBounds(pts, { padding: [40, 40], maxZoom: 16 }); };
		fit();
		// The map sits inside a closed <details>: size it when it is opened.
		var d = el.closest('details');
		if (d) d.addEventListener('toggle', function () { if (d.open) setTimeout(fit, 50); });
	});
})();
