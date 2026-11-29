// Inside the buildings you can enter: what kind of building it is, how each floor is laid out, and what each room holds.
//
// types: one entry per kind of building. Real Denver's buildings pick a type from their OpenStreetMap tags (map) and name (names).
//   sign: words over the door ('' for none; the building's real name is used when it has one), color: the sign's colour
//   theme: the loot table in building-themes.js
//   ground / upper: the ground floor's and upper floors' layout:
//     layout 'rooms'  a corridor beside the stairs with rooms off it
//     layout 'open'   one big hall, with a back room partitioned off
//     rooms: room kinds handed out in order (repeating)
//   maxFloors: how many floors you can climb (the rest of a tall building is sealed above)
// rooms: what goes in each kind of room: [furniture, how many, where]. Where: 'wall' (against a wall), 'center',
//   'rows' (lined up in rows), 'any', 'end' (middle of the far wall). Furniture names are in furniture.js.
Rebirth.content.roomPlans = {
  types: {
    home:   { sign: '', theme: 'home', maxFloors: 4, ground: { layout: 'rooms', rooms: ['living', 'kitchen', 'bedroom', 'bathroom'] }, upper: { layout: 'rooms', rooms: ['bedroom', 'living', 'kitchen', 'bathroom', 'bedroom'] } },
    office: { sign: 'OFFICES', color: '#9aa8b8', theme: 'office', maxFloors: 4, ground: { layout: 'open', rooms: ['lobby', 'breakroom'] }, upper: { layout: 'open', rooms: ['openOffice', 'meeting'] } },
    store:  { sign: 'MARKET', color: '#c9b24a', theme: 'store', maxFloors: 2, ground: { layout: 'open', rooms: ['sales', 'storeroom'] }, upper: { layout: 'rooms', rooms: ['storeroom', 'officeRoom', 'storeroom'] } },
    clinic: { sign: 'CLINIC', color: '#5ac08a', theme: 'clinic', maxFloors: 3, ground: { layout: 'rooms', rooms: ['waiting', 'pharmacy', 'exam', 'exam'] }, upper: { layout: 'rooms', rooms: ['ward', 'exam', 'ward', 'officeRoom'] } },
    police: { sign: 'POLICE', color: '#5a8ad0', theme: 'police', maxFloors: 3, ground: { layout: 'rooms', rooms: ['frontdesk', 'cells', 'armory', 'cells'] }, upper: { layout: 'rooms', rooms: ['officeRoom', 'armory', 'officeRoom', 'meeting'] } },
    garage: { sign: 'AUTO REPAIR', color: '#d0703a', theme: 'garage', maxFloors: 2, ground: { layout: 'open', rooms: ['bay', 'storeroom'] }, upper: { layout: 'rooms', rooms: ['officeRoom', 'storeroom'] } },
    hotel:  { sign: 'HOTEL', color: '#c98a5a', theme: 'hotel', maxFloors: 4, ground: { layout: 'open', rooms: ['hotelLobby', 'diningSmall'] }, upper: { layout: 'rooms', rooms: ['hotelRoom', 'hotelRoom', 'bathroom', 'hotelRoom'] } },
    diner:  { sign: 'DINER', color: '#e0584c', theme: 'diner', maxFloors: 2, ground: { layout: 'open', rooms: ['dining', 'kitchenPro'] }, upper: { layout: 'rooms', rooms: ['storeroom', 'officeRoom'] } },
    church: { sign: '', theme: 'church', maxFloors: 1, ground: { layout: 'open', rooms: ['nave', 'vestry'] }, upper: { layout: 'open', rooms: ['nave'] } },
    school: { sign: 'LIBRARY', color: '#8a9ad0', theme: 'school', maxFloors: 3, ground: { layout: 'rooms', rooms: ['library', 'classroom', 'officeRoom'] }, upper: { layout: 'rooms', rooms: ['classroom', 'classroom', 'library'] } }
  },
  // OpenStreetMap tags -> building type (checked in order: amenity / shop / building kind)
  map: {
    apartments: 'home', residential: 'home', house: 'home', dormitory: 'home', terrace: 'home',
    office: 'office', government: 'office', bank: 'office', courthouse: 'police', public: 'office',
    retail: 'store', supermarket: 'store', convenience: 'store', kiosk: 'store', mall: 'store', clothes: 'store',
    hospital: 'clinic', clinic: 'clinic', pharmacy: 'clinic', doctors: 'clinic', dentist: 'clinic',
    police: 'police', fire_station: 'police',
    industrial: 'garage', warehouse: 'garage', garage: 'garage', garages: 'garage', car_repair: 'garage', fuel: 'garage', parking: 'garage',
    hotel: 'hotel', hostel: 'hotel', motel: 'hotel',
    restaurant: 'diner', cafe: 'diner', bar: 'diner', pub: 'diner', fast_food: 'diner', nightclub: 'diner',
    church: 'church', cathedral: 'church', chapel: 'church', place_of_worship: 'church', temple: 'church',
    school: 'school', college: 'school', university: 'school', library: 'school', theatre: 'school'
  },
  // words in a building's real name that decide its type
  names: [[/hotel|inn\b|suites/i, 'hotel'], [/lofts|apartments|condo|flats|residences|tower on/i, 'home'], [/church|cathedral|temple|chapel/i, 'church'],
    [/hospital|clinic|medical|health/i, 'clinic'], [/police|sheriff|fire/i, 'police'], [/garage|auto|motor/i, 'garage'], [/library|school|college|university|museum/i, 'school'],
    [/grill|cafe|café|bar\b|pub\b|kitchen|restaurant|diner|brewing|tavern/i, 'diner'], [/market|store|shop/i, 'store']],
  rooms: {
    living:      [['couch', 1, 'wall'], ['tv', 1, 'wall'], ['table', 1, 'center'], ['cabinet', 1, 'wall'], ['plant', 1, 'wall']],
    kitchen:     [['stove', 1, 'wall'], ['fridge', 1, 'wall'], ['sink', 1, 'wall'], ['counter', 1, 'wall'], ['table', 1, 'center'], ['chair', 2, 'center']],
    bedroom:     [['bed', 1, 'wall'], ['cabinet', 1, 'wall'], ['desk', 1, 'wall'], ['chair', 1, 'any']],
    bathroom:    [['toilet', 1, 'wall'], ['sink', 1, 'wall'], ['tub', 1, 'wall']],
    lobby:       [['counter', 1, 'center'], ['couch', 2, 'wall'], ['plant', 2, 'wall'], ['chair', 2, 'any']],
    openOffice:  [['workdesk', 8, 'rows'], ['chair', 4, 'rows'], ['cabinet', 2, 'wall'], ['plant', 1, 'wall']],
    meeting:     [['table', 2, 'center'], ['chair', 6, 'center'], ['tv', 1, 'wall']],
    breakroom:   [['fridge', 1, 'wall'], ['vending', 1, 'wall'], ['counter', 1, 'wall'], ['sink', 1, 'wall'], ['table', 1, 'center'], ['chair', 3, 'center']],
    sales:       [['shelf', 10, 'rows'], ['counter', 1, 'wall'], ['fridge', 2, 'wall'], ['vending', 1, 'wall']],
    storeroom:   [['shelf', 3, 'wall'], ['crate', 6, 'any'], ['drum', 1, 'any']],
    waiting:     [['chair', 6, 'wall'], ['counter', 1, 'wall'], ['plant', 1, 'wall'], ['vending', 1, 'wall']],
    pharmacy:    [['shelf', 4, 'rows'], ['counter', 1, 'wall'], ['cabinet', 2, 'wall']],
    exam:        [['hbed', 1, 'wall'], ['cabinet', 1, 'wall'], ['sink', 1, 'wall'], ['desk', 1, 'wall']],
    ward:        [['hbed', 4, 'wall'], ['cabinet', 2, 'wall'], ['chair', 1, 'any']],
    frontdesk:   [['counter', 1, 'center'], ['desk', 2, 'wall'], ['chair', 3, 'any'], ['cabinet', 1, 'wall']],
    cells:       [['bars', 1, 'end'], ['bed', 2, 'wall'], ['toilet', 1, 'wall']],
    armory:      [['locker', 4, 'wall'], ['table', 1, 'center'], ['crate', 2, 'any']],
    officeRoom:  [['desk', 2, 'wall'], ['cabinet', 2, 'wall'], ['chair', 2, 'any'], ['bookshelf', 1, 'wall']],
    bay:         [['bench', 3, 'wall'], ['tires', 3, 'any'], ['drum', 3, 'any'], ['crate', 2, 'any'], ['cabinet', 1, 'wall']],
    hotelLobby:  [['counter', 1, 'center'], ['couch', 3, 'wall'], ['plant', 3, 'wall'], ['table', 1, 'center']],
    hotelRoom:   [['bed', 1, 'wall'], ['tv', 1, 'wall'], ['cabinet', 1, 'wall'], ['desk', 1, 'wall'], ['chair', 1, 'any']],
    diningSmall: [['table', 3, 'rows'], ['chair', 6, 'rows'], ['bar', 1, 'wall']],
    dining:      [['booth', 3, 'wall'], ['table', 4, 'rows'], ['chair', 8, 'rows'], ['bar', 1, 'wall']],
    kitchenPro:  [['stove', 2, 'wall'], ['counter', 2, 'wall'], ['fridge', 2, 'wall'], ['sink', 1, 'wall']],
    nave:        [['pew', 10, 'rows'], ['altar', 1, 'end']],
    vestry:      [['cabinet', 2, 'wall'], ['table', 1, 'center'], ['chair', 2, 'any']],
    classroom:   [['desk', 8, 'rows'], ['chair', 6, 'rows'], ['table', 1, 'end'], ['bookshelf', 1, 'wall']],
    library:     [['bookshelf', 8, 'rows'], ['table', 2, 'center'], ['chair', 4, 'center']]
  }
};
