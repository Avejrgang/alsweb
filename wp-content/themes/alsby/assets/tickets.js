/* Billetsalg: Conventus ticket boxes.
   - Hides a ticket series once all of its dates have passed (the box stays in the
     page content, so it comes back only if Conventus shows a future date).
   - Shows a short note when no series are left.
   - Adds classes so theme.css can style the box (Conventus writes inline styles). */
(function () {
	var MONTHS = { jan: 0, feb: 1, mar: 2, apr: 3, maj: 4, jun: 5, jul: 6, aug: 7, sep: 8, okt: 9, nov: 10, dec: 11 };
	var now = new Date();

	// "Fredag 05. mar 2027 kl. 20:00" -> Date (counts until the end of that day).
	function parse(text) {
		var m = /(\d{1,2})\.\s*([a-zæøå]{3})[a-zæøå]*\.?\s+(\d{4})/i.exec(text);
		if (!m || !(m[2].toLowerCase() in MONTHS)) return null;
		return new Date(+m[3], MONTHS[m[2].toLowerCase()], +m[1], 23, 59);
	}

	var boxes = document.querySelectorAll('.page-ticket');
	if (!boxes.length) return;
	var visible = 0;

	boxes.forEach(function (box) {
		var table = box.querySelector('table');
		if (!table) return;
		table.classList.add('ticket');
		table.removeAttribute('width');
		var cells = table.querySelectorAll('td');
		if (cells[0]) cells[0].classList.add('ticket__title');
		if (cells[1]) cells[1].classList.add('ticket__body');

		var dates = Array.prototype.map.call(box.querySelectorAll('.cvt_uos'), function (el) {
			el.classList.add('ticket__date');
			return parse(el.textContent);
		}).filter(Boolean);
		// Unknown format: keep the box rather than hide something by mistake.
		var upcoming = !dates.length || dates.some(function (d) { return d >= now; });
		if (upcoming) {
			visible++;
		} else {
			box.hidden = true;
		}
	});

	if (!visible) {
		var note = document.createElement('p');
		note.className = 'ticket-empty';
		note.innerHTML = 'Der er ingen arrangementer med billetsalg lige nu. Se hvad der sker i <a href="/alsweb/kalender/">kalenderen</a>.';
		boxes[boxes.length - 1].after(note);
	}
})();
