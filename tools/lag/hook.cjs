// what the film needs from inside the game, added to this copy only
const fs = require('fs');
module.exports = c => {
  const names = ['S','camera','scene','renderer','CARS','PAINT','PLACES','ROUTES','CAMS','traffic','PEDS','AP','NAV','SITE','MCD','MCDB','aroutes','segs','roads','R3','TERR','K','SIG','ACC','MP','QUEST','BORDER','LIMIT','CAMPS','SGN','JCT','bgrid','inBox','nearest','segDist','sun','fog','hemi','HOUSES','NEARB','STATIONS','WB','LANDMARK','GAR','CK','player_','respawnCar','PK','coastY','stars','sunSprite','SEABR','jacks','NAVB','clouds','STAD','ICON','ISTA','POSTS','CIVIC','MINI','BEACH','DEPOT','NAMES','headGlow','bldChunks','ZOOM','routeDirty_','TT','drops','SKY','rain','poleGrid','UNSUR','worldChunks','plantTiles','forest','ADR','PACE','grass','LITE','ground','terrTiles','frameN'];
  let s = "\nObject.assign(window.__H = {}, { get player() { return player; } });\n";
  const get = names.filter(n => n !== 'player_').map(n => `get ${n}() { try { return ${n}; } catch (_) { return undefined; } }`);
  const fn = ['H','liftHere','deckLift','setPlayerCar','applyAtmos','setAuto','driveTo','startRoute','pickRoute','goPlace','setSig','chunkVis','onWater','camLabel','buildCockpit','setGfx','placeOn','navReplan','apFind','physics','areaName','setCruise','accident','inScene','questLoad','ensureExtra','warmCabin','paintSky','rebuildEnv','drawMap','loadStrada','updateBoards','startTrial','placeCp','buildCar','addCarLamps','toast','navPlan','apFindFrom','nextRoad','siteGet','crashSound','accident','backToRoad','setRadio','cycleCam'].map(n => `${n}: (typeof ${n} !== 'undefined' ? ${n} : null)`);
  const set = ['route','camSnap','bldT','look','lookK','inGarage','running','curWx','curTime','composer','player','lastDrag','orbitA','trafficOn'].map(n => `get ${n}() { return ${n}; }, set ${n}(v) { ${n} = v; }`).filter(q => !/trafficOn/.test(q));
  s = `\nwindow.__H = { ${[...get, ...fn, ...set].join(', ')} };\n`;
  s += 'window.__placeCp = placeCp;\nwindow.__H.plantCount = plantTiles.reduce((n, q) => n + q.n, 0) + "/" + Math.round(plantTiles.reduce((n, q) => n + q.x + q.y * 3, 0)); window.__H.boxCount = boxes.length;\n'; const i = c.lastIndexOf('})();'); c = c.slice(0, i) + s + c.slice(i);
  const mark = "document.body.classList.toggle('incab', inCab);"; if (!c.includes(mark)) throw new Error('camera mark');
  c = c.replace(mark, m => m + " if (window.__cam && window.__cam(camera, dt)) { camPos.copy(camera.position); camera.updateProjectionMatrix(); camera.updateMatrixWorld(); }");
  // running ahead without drawing, to let traffic fill up before a shot
  const rd = "if (!S.paused || PACE.draw || dragId !== null || frameN % 4 === 0) {"; if (!c.includes(rd)) throw new Error('draw line'); c = c.replace(rd, 'if (!window.__nodraw && (!S.paused || PACE.draw || dragId !== null || frameN % 4 === 0)) {');
  // steady picture size: no dropping of resolution on a slow computer
  const ad = 'function adaptRes(dt) {'; if (!c.includes(ad)) throw new Error('adaptRes'); c = c.replace(ad, ad + ' if (window.__steady !== false) return;');
  const fr = 'try { frameDraw(now); ok = true;'; if (!c.includes(fr)) throw new Error('frame'); c = c.replace(fr, 'try { const __a = performance.now(); frameDraw(now); const __b = performance.now(); if (window.__ft) window.__ft(__a, __b); ok = true;');
  return c; };
