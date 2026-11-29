// Furniture you can search inside buildings. Walk up to one and press E (or USE / the A button) to search it.
//   label: what the button says. time: seconds a search takes (you can't move far while searching).
//   finds: [fewest, most] items found. empty: the chance there's nothing at all.
//   loot: [item, weight] (items as in loot.js). refill: seconds until a searched container may hold something again.
// byRoom: in these rooms, some items are more likely (weights multiplied). This also sets what lies on the floor there.
Rebirth.content.containers = {
  refill: 900,
  types: {
    fridge:    { label: 'FRIDGE', time: 1.6, finds: [1, 2], empty: 0.25, loot: [['cans', 0.7], ['meds', 0.15], ['scrap', 0.15]] },
    cabinet:   { label: 'CABINET', time: 2.2, finds: [1, 3], empty: 0.2, loot: [['meds', 0.3], ['scrap', 0.35], ['ammo', 0.2], ['gem', 0.1], ['cans', 0.05]] },
    locker:    { label: 'LOCKER', time: 2.4, finds: [1, 3], empty: 0.2, loot: [['ammo', 0.5], ['meds', 0.2], ['scrap', 0.2], ['gem', 0.1]] },
    desk:      { label: 'DESK', time: 1.8, finds: [1, 2], empty: 0.3, loot: [['scrap', 0.45], ['ammo', 0.2], ['meds', 0.2], ['gem', 0.15]] },
    workdesk:  { label: 'DESK', time: 1.6, finds: [1, 2], empty: 0.35, loot: [['scrap', 0.5], ['ammo', 0.15], ['meds', 0.2], ['gem', 0.15]] },
    counter:   { label: 'COUNTER', time: 2.0, finds: [1, 3], empty: 0.25, loot: [['cans', 0.4], ['scrap', 0.35], ['meds', 0.15], ['ammo', 0.1]] },
    crate:     { label: 'CRATE', time: 2.6, finds: [1, 3], empty: 0.2, loot: [['scrap', 0.4], ['vparts', 0.3], ['ammo', 0.2], ['cans', 0.1]] },
    shelf:     { label: 'SHELF', time: 1.4, finds: [1, 2], empty: 0.35, loot: [['cans', 0.5], ['scrap', 0.3], ['meds', 0.2]] },
    bookshelf: { label: 'BOOKSHELF', time: 1.4, finds: [1, 1], empty: 0.5, loot: [['scrap', 0.6], ['gem', 0.25], ['meds', 0.15]] },
    stove:     { label: 'OVEN', time: 1.2, finds: [1, 1], empty: 0.5, loot: [['cans', 0.8], ['scrap', 0.2]] },
    sink:      { label: 'SINK CABINET', time: 1.4, finds: [1, 2], empty: 0.4, loot: [['meds', 0.5], ['scrap', 0.4], ['cans', 0.1]] },
    vending:   { label: 'VENDING MACHINE', time: 3.0, finds: [1, 3], empty: 0.3, loot: [['cans', 0.8], ['scrap', 0.2]] },
    bench:     { label: 'WORKBENCH', time: 2.2, finds: [1, 3], empty: 0.25, loot: [['vparts', 0.5], ['scrap', 0.4], ['ammo', 0.1]] },
    bar:       { label: 'BAR', time: 1.8, finds: [1, 2], empty: 0.3, loot: [['cans', 0.5], ['meds', 0.2], ['scrap', 0.3]] },
    altar:     { label: 'ALTAR', time: 2.0, finds: [1, 1], empty: 0.5, loot: [['gem', 0.4], ['meds', 0.4], ['tooth', 0.2]] }
  },
  byRoom: {
    armory: { ammo: 2.5 }, frontdesk: { ammo: 1.5 }, cells: { scrap: 1.5 },
    pharmacy: { meds: 2.5 }, exam: { meds: 2 }, ward: { meds: 2 }, waiting: { meds: 1.4 },
    bay: { vparts: 2.5, scrap: 1.5 }, storeroom: { cans: 1.5, scrap: 1.5 },
    kitchen: { cans: 2 }, kitchenPro: { cans: 2.5 }, breakroom: { cans: 1.8 }, dining: { cans: 1.5 }, diningSmall: { cans: 1.5 },
    bathroom: { meds: 2 }, bedroom: { meds: 1.3, gem: 1.4 }, hotelRoom: { gem: 1.6, meds: 1.3 }, living: { scrap: 1.3 },
    openOffice: { scrap: 1.5, gem: 1.2 }, officeRoom: { scrap: 1.4, ammo: 1.2 }, library: { gem: 1.5 }, nave: { gem: 1.5, tooth: 2 }
  }
};
