import sys
import curses
import parsing
import ikoubaz_algo
import draw_maze

def main():
    size = len(sys.argv)
    if size != 2 or sys.argv[1] != "config.txt":
        raise ValueError("you have to run the prorjet by this way --> python3 a_maze_ing.py config.txt")
    config_data = parsing.parse_config("config.txt")
    if config_data == None:
        return
    maze = ikoubaz_algo.algo(config_data)
    curses.wrapper(draw_maze.draw, maze, config_data)

if __name__ == "__main__":
    main()
    