"""Terminal title screen and ASCII key art for ASHEN REALMS."""
import os
import sys

POSTER = r"""
                         .          *             .
              .                    _..._
                         .       .-'     '-.             *
        *                      .'  .-"-.   '.
                              .'   /     \    '.
             _               /    /  _    \     \
            / \       .     ;    |  (_)   |     ;
           /___\            |    |   _    |     |
          |  _  |       .    ;     \ (_)  /     ;
      ____| |_| |____        \      '---'      /
     /   _  ___  _   \   .     '.             .'       .
    /___/ \/   \/ \___\          '-._______.-'
       /  /|   |\  \                 ||
      /__/ |___| \__\          _____ || _____
          /____\             /  _  \||/  _  \
         /|    |\           /__/ \__||__/ \__\
        /_|____|_\             /   _  _   \
          /    \              /___/ \/ \___\
     ____/______\____             /_/\_\
    /  _   _   _   _  \
   /__/ \_/ \_/ \_/ \__\       .      .
       /  ASHEN  \
      /  REALMS   \
     /_____________\

   ___    ____   _   _  _____  _   _
  / _ \  / ___| | | | || ____|| \ | |
 | |_| | \___ \ | |_| ||  _|  |  \| |
  \___/  |____/  \___/ |_____| |_| \_|

  ____   _____   _       _     __  __  ____
 |  _ \ | ____| / \     | |   |  \/  |/ ___|
 | |_) ||  _|  / _ \    | |   | |\/| | |  _
 |  _ < | |___/ ___ \   | |___| |  | | |_| |
 |_| \_\|_____/_/   \_\  |_____|_|  |_|\____|

          A KINGDOM BURIED IN ASH.
          A RELIC WAITING IN THE DARK.

       [ W A S D ]  EXPLORE   [ G ]  GATHER
       [ Z ]  MAKE CAMP       [ K ]  MASTER SKILLS
       [ Q ]  HUNT THE RELIC  [ X ]  LEAVE NOTHING

                  - THE FOG REMEMBERS -

"""


def show_splash():
    """Render the game's ASCII poster before the first menu."""
    if sys.stdout.isatty() and "NO_COLOR" not in os.environ:
        gold = "\033[38;5;180m"
        ash = "\033[38;5;245m"
        crimson = "\033[38;5;167m"
        reset = "\033[0m"
        for index, line in enumerate(POSTER.splitlines()):
            color = gold if 23 <= index <= 35 else crimson if index in (37, 38) else ash
            print(color + line + reset)
    else:
        print(POSTER)
    input("\nThe ash is waiting. Press Enter to begin...")
