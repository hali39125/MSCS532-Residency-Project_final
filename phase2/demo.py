from ridelink import RideLink

if __name__ == '__main__':
    engine = RideLink()
    engine.add_driver('A', 100, 100)
    engine.add_driver('B', 400, 100)
    engine.add_driver('C', 600, 100, False)
    print('Initial grid:', engine.grid)
    engine.update_location('A', 800, 100)
    print('After A crosses cells:', engine.grid)
    print('Match near (120,100):', engine.match(120, 100))
    engine.set_availability('B', False)
    print('After B becomes busy:', engine.match(120, 100))
    print('Stats:', engine.stats())
    print('Distance stub (meters):', engine.eta('A', 120, 100))
