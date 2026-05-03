#!/usr/bin/env python3

import sys
import curses
from game import play_hangman_minigame


def main():
    """Main entry point for the Hangman game"""

    player_name = "Player1" # Futur enhancement: player personalization
    
    use_color = True
    
    # Check command line arguments
    if len(sys.argv) > 1:
        player_name = sys.argv[1]
    if len(sys.argv) > 2:
        use_color = sys.argv[2].lower() in ['true', '1', 'yes', 'color']
    
    print(f"Starting Hangman game for {player_name}...")
    print("Press any key to begin...")
    
    try:
        result = play_hangman_minigame(player_name, use_color)
        
        # Print final results after curses ends
        print("\n" + "="*50)
        print("GAME RESULTS")
        print("="*50)
        if result.abandoned:
            print(f"Game abandoned by {player_name}")
        elif result.won:
            print(f"Congratulations {player_name}! You won!")
        else:
            print(f"Sorry {player_name}, you lost!")
        
        print(f"Letters revealed: {result.letters_guessed}")
        print(f"Total winnings: ${result.letters_guessed * 2000}")
        print(f"Attempts remaining: {result.attempts_left}")
        print("="*50)
        
    except KeyboardInterrupt:
        print("\n\nGame interrupted by user")
    except Exception as e:
        print(f"\nAn error occurred: {e}")
    finally:
        curses.endwin()


if __name__ == "__main__":
    main()