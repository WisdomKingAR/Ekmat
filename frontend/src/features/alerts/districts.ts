// Approximate position of each district headquarters, keyed by the names used in the KCC data.
// Entered by the team. The nearest one can be wrong close to a border, so the farmer can change it.
export const DISTRICTS: Record<string, [lat: number, lon: number]> = {
  AHMADNAGAR: [19.095, 74.749], AKOLA: [20.709, 77.008], AMRAVATI: [20.937, 77.779],
  AURANGABAD: [19.876, 75.343], BEED: [18.989, 75.76], BHANDARA: [21.167, 79.65],
  BULDANA: [20.529, 76.184], CHANDRAPUR: [19.962, 79.296], DHULE: [20.904, 74.775],
  GADCHIROLI: [20.185, 80.0], GONDIYA: [21.462, 80.195], HINGOLI: [19.717, 77.149],
  JALGAON: [21.008, 75.562], JALNA: [19.835, 75.882], KOLHAPUR: [16.705, 74.243],
  LATUR: [18.408, 76.56], MUMBAI: [19.076, 72.878], NAGPUR: [21.146, 79.088],
  NANDED: [19.138, 77.321], NANDURBAR: [21.37, 74.24], NASIK: [19.998, 73.79],
  OSMANABAD: [18.186, 76.042], PALGHAR: [19.697, 72.765], PARBHANI: [19.261, 76.775],
  PUNE: [18.52, 73.857], RAIGARH: [18.641, 72.872], RATNAGIRI: [16.99, 73.312],
  SANGLI: [16.852, 74.582], SATARA: [17.68, 74.018], SINDHUDURG: [16.12, 73.69],
  SOLAPUR: [17.66, 75.906], THANE: [19.218, 72.978], WARDHA: [20.745, 78.602],
  WASHIM: [20.11, 77.133], YEVATMAL: [20.389, 78.12],
};

const MAX_KM = 120; // farther than this from every headquarters is treated as outside Maharashtra

/** Nearest district to a position, or null when far from all of them. Runs in the browser only. */
export function nearestDistrict(lat: number, lon: number): string | null {
  let best: string | null = null;
  let bestKm = MAX_KM;
  const shrink = Math.cos((lat * Math.PI) / 180);
  for (const [name, [a, b]] of Object.entries(DISTRICTS)) {
    const km = 111 * Math.hypot(lat - a, (lon - b) * shrink);
    if (km < bestKm) [best, bestKm] = [name, km];
  }
  return best;
}
