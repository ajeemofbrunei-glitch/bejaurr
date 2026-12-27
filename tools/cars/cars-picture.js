// The small pictures of the cars for My garage and Add a car, assets/style/cars.webp: 6 across, in the order below, every car in white paint on nothing (see-through).
// Under them the same cells again, white where the car has paint: index.html (GAR.pic) puts the player's own colour there, so one picture does for every colour.
//   npm i three@0.128.0 --prefix /tmp/three && node tools/cars/mods-picture.mjs /tmp/three tools/cars/cars-picture.js        (needs playwright)
// A new car: add it at the end of ORDER here and to GAR.PIC in index.html.
const ORDER = ['Compact', 'Hatchback', 'MPV', 'Pickup', 'Sedan', 'Sports car', 'Coupe', 'SUV', 'Off-roader', 'Wagon', "Stinger '96", "Phoenix '93", 'Muscle Classic', "Cruiser '53", "Lowrider '64", 'Box 4x4'], FAR = [5.7, 6.1, 7, 7.6, 6.6, 6.4, 6.4, 6.9, 6.4, 6.8, 6.4, 6.7, 7.1, 7.9, 8.1, 7.3], /* from how far each is seen, so that it fills its cell */ W = 192, H = 109, ACROSS = 6;
window.pages = () => { const down = Math.ceil(ORDER.length / ACROSS), c = document.createElement('canvas'), g = c.getContext('2d'); c.width = W * ACROSS; c.height = H * down * 2;
  ORDER.forEach((n, i) => { const v = { az: 38, el: 11, dist: FAR[i], tx: .22, ty: .62, bare: true }, x = i % ACROSS * W, y = Math.floor(i / ACROSS) * H; g.drawImage(window.shot(n, '', 1, W * 3, H * 3, v), x, y, W, H); g.drawImage(window.shot(n, '', 1, W * 3, H * 3, { ...v, mask: true }), x, y + H * down, W, H); });
  return { cars: c.toDataURL('image/webp', .76) }; };
