// Interiors: t in [0,1) classroom at night study, [1,2) dorm by moonlight, [2,3) exam hall in June,
// [3,4) library at night, [4,5) office at night, [5,6) rented room at dusk, [6,7) subway car.
//   node tools/still.mjs --proof sets_rooms --sheet 0.5:6.5 --n 7 --cols 2 --tile 480 --out _review/sets_tmp.png
import {Frame} from '../kit/frame';
import {classroom, dorm, examHall, ROOM_LIGHTS} from '../kit/sets/interiors';
import {library} from '../kit/sets/interiors_campus';
import {office, rentedRoom, subwayCar} from '../kit/sets/interiors_city';

export function draw(F: Frame): void {
  const k = Math.floor(F.t);
  if (k === 0) {
    F.light = ROOM_LIGHTS.tubes;
    F.layer(1, () => classroom(F, {}));
  } else if (k === 1) {
    F.light = ROOM_LIGHTS.moon;
    F.layer(1, () => dorm(F, {phone: 1}));
  } else if (k === 2) {
    F.light = ROOM_LIGHTS.june;
    F.layer(1, () => examHall(F, {clock: 10 * 3600 + 25 * 60}));
  } else if (k === 3) {
    F.light = ROOM_LIGHTS.lamp;
    F.layer(1, () => library(F, {}));
  } else if (k === 4) {
    F.light = ROOM_LIGHTS.office;
    F.layer(1, () => office(F, {}));
  } else if (k === 5) {
    F.light = ROOM_LIGHTS.dusk;
    F.layer(1, () => rentedRoom(F, {bulb: 0.6}));
  } else {
    F.light = ROOM_LIGHTS.tubes;
    F.layer(1, () => subwayCar(F, {}));
  }
}
