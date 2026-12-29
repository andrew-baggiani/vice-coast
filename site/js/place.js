// Which town is loaded. One town at a time: changing it reloads the page.
const KEY = 'vicecoast_town', read = () => { const n = /town=(\w+)/; try { const q = n.exec(location.search) || n.exec(location.hash); if (q) return q[1]; } catch (e) { } try { const s = localStorage.getItem(KEY); if (s) return s; } catch (e) { } return n.exec(window.name || '')?.[1]; };
export const TOWN = read() == 'venice' ? 'venice' : 'coast', VENICE = TOWN == 'venice';
export const TOWNS = { coast: 'Last Resort', venice: 'Venice, Florida' };
export function goTown(t) { try { localStorage.setItem(KEY, t); } catch (e) { } window.name = 'town=' + t; if (/town=/.test(location.search + location.hash)) { history.replaceState(null, '', location.pathname); } location.reload(); }
