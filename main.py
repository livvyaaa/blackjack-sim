import sim

def main():
    ev, variance, player_edge = sim.run_sim()
    print((ev, variance, player_edge))
    print("house edge =", -player_edge)

if __name__ == "__main__":
    main()