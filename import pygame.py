import pygame
import sys
import random
import os
import time

# Initialize Pygame
pygame.init()

# Set up the window dimensions
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
center_x = WINDOW_WIDTH // 2
center_y = WINDOW_HEIGHT // 2

# Set the window title
pygame.display.set_caption("Uno")

# Global variables for game state
players_hand = []
player_hand_y = WINDOW_HEIGHT - 160
card_to_deal = None
deck = []
discard_pile = []
ai_hand = []
current_player = 'player' # 'player' or 'ai'
direction = 1 # 1 for clockwise, -1 for counter-clockwise
game_state = 'DEALING' # 'DEALING', 'PLAYING', 'WILD_CHOICE', 'GAME_OVER'

# Game font
font_large = pygame.font.Font(None, 48)
font_small = pygame.font.Font(None, 32)

# --- Colors and Card Data (Expanded from original) ---
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_BLUE = (30, 58, 138)  # Card back color

CARD_COLORS_RGB = {'R': RED, 'G': GREEN, 'B': BLUE, 'Y': YELLOW, 'W': BLACK}
CARD_COLORS_NAME = {'R': 'Red', 'G': 'Green', 'B': 'Blue', 'Y': 'Yellow'}

# Note: The original code's image loading path is local, so this version will use placeholder cards
# by dynamically generating the card surfaces instead. This makes the code self-contained.

def create_card_surface(card_info):
    """
    Dynamically creates the card's visual surface, similar to get_card_surface.
    This replaces the need for local image files.
    """
    card_value = card_info['value']
    card_color = card_info['color']
    
    surface = pygame.Surface((95, 140), pygame.SRCALPHA)
    
    # Determine background and text colors
    if card_color == 'W':
        bg_color = BLACK
        text_color = WHITE
    else:
        bg_color = CARD_COLORS_RGB[card_color]
        text_color = BLACK
        
    # Draw card with rounded corners and border
    pygame.draw.rect(surface, bg_color, (0, 0, 95, 140), border_radius=15)
    pygame.draw.rect(surface, WHITE, (0, 0, 95, 140), width=2, border_radius=15)
    
    # Add text for value
    display_text = card_value.upper()
    if card_value == 's': display_text = 'SKIP'
    if card_value == 'd': display_text = '+2'
    if card_value == 'r': display_text = 'REV'
    if card_value == 'ww': display_text = 'WILD'
    if card_value == 'wd': display_text = '+4'

    text_surface = font_small.render(display_text, True, text_color)
    text_rect = text_surface.get_rect(center=(95 // 2, 140 // 2))
    surface.blit(text_surface, text_rect)
    
    # If it's a wild card with a chosen color, add that text
    if 'wild_chosen_color' in card_info and card_info['wild_chosen_color'] is not None:
        chosen_color_text = font_small.render(card_info['wild_chosen_color'].upper(), True, BLACK)
        chosen_color_rect = chosen_color_text.get_rect(center=(95 // 2, 140 - 20))
        surface.blit(chosen_color_text, chosen_color_rect)
    
    return surface

def create_uno_deck():
    """creates a 108 card uno deck with the provided file naming convention"""
    deck = []
    
    # Add colored cards with their values and a color attribute
    for color in ['R', 'G', 'Y', 'B']:
        # Add 0 card
        deck.append({'value': '0', 'color': color})
        # Add two of each number from 1-9
        for val in ['1', '2', '3', '4', '5', '6', '7', '8', '9']:
            deck.append({'value': val, 'color': color})
            deck.append({'value': val, 'color': color})
        # Add two of each action card (s, d, r)
        for val in ['s', 'd', 'r']:
            deck.append({'value': val, 'color': color})
            deck.append({'value': val, 'color': color})
    
    # Add 4 of each wild card
    for _ in range(4):
        deck.append({'value': 'ww', 'color': 'W'})  # Wild
        deck.append({'value': 'wd', 'color': 'W'})  # Wild Draw 4
    
    random.shuffle(deck)
    return deck


def deal_one_card(hand_to_deal_to, card_index_in_hand):
    """
    Sets up a single card to be dealt and animated to a hand.
    """
    global deck
    if deck:
        card_info = deck.pop(0)
        card_surface = create_card_surface(card_info)
        
        # Create a rect for the card at the center deck position
        start_rect = card_surface.get_rect(center=(center_x, center_y))
        
        # Define the target position
        if hand_to_deal_to == 'player':
            target_x = 100 + card_index_in_hand * 100
            target_y = player_hand_y
        else: # AI hand
            target_x = 100 + card_index_in_hand * 100
            target_y = 20 # Top of the screen
            
        return {
            'info': card_info,
            'surface': card_surface,
            'rect': start_rect,
            'target_pos': (target_x, target_y),
            'speed': 10 # Speed of the card animation
        }
    return None

def update_dealing_animation(hand):
    """
    Updates the position of the card being dealt each frame.
    """
    global card_to_deal, game_state
    if card_to_deal:
        current_x, current_y = card_to_deal['rect'].x, card_to_deal['rect'].y
        target_x, target_y = card_to_deal['target_pos']
        speed = card_to_deal['speed']

        dist_x = target_x - current_x
        dist_y = target_y - current_y
        
        if abs(dist_x) > speed or abs(dist_y) > speed:
            card_to_deal['rect'].x += speed * (dist_x / (abs(dist_x) + abs(dist_y))) if (abs(dist_x) + abs(dist_y)) > 0 else 0
            card_to_deal['rect'].y += speed * (dist_y / (abs(dist_x) + abs(dist_y))) if (abs(dist_x) + abs(dist_y)) > 0 else 0
        else:
            card_to_deal['rect'].topleft = card_to_deal['target_pos']
            hand.append(card_to_deal)
            card_to_deal = None

# --- Game Logic Functions ---

def is_valid_play(card_info_to_play):
    """Checks if a card can be played on the top card of the discard pile."""
    if not discard_pile:
        return True
    
    top_card_info = discard_pile[-1]['info']
    
    # A wild card is always a valid play
    if card_info_to_play['color'] == 'W':
        return True
    
    # Check against the wild card's chosen color, if applicable
    if 'wild_chosen_color' in top_card_info and top_card_info['wild_chosen_color'] is not None:
        return card_info_to_play['color'] == top_card_info['wild_chosen_color'] or card_info_to_play['value'] == top_card_info['value']
    else:
        return card_info_to_play['color'] == top_card_info['color'] or card_info_to_play['value'] == top_card_info['value']

def apply_card_effect(card_info):
    """Applies the effect of a special card."""
    global current_player, direction, game_state

    if card_info['value'] == 'r': # Reverse
        direction *= -1
    elif card_info['value'] == 's': # Skip
        # The next_turn function will handle the skip by switching twice
        pass
    elif card_info['value'] == 'd': # Draw Two
        next_player_hand = ai_hand if current_player == 'player' else players_hand
        for _ in range(2):
            deal_card_to_hand(next_player_hand)
        # Skip the next player's turn
        next_turn()
    elif card_info['value'] == 'wd': # Wild Draw 4
        next_player_hand = ai_hand if current_player == 'player' else players_hand
        for _ in range(4):
            deal_card_to_hand(next_player_hand)
        # Skip the next player's turn
        next_turn()

def next_turn():
    """Switches the turn to the next player."""
    global current_player
    if direction == 1: # Clockwise
        if current_player == 'player':
            current_player = 'ai'
        else:
            current_player = 'player'
    else: # Counter-clockwise
        if current_player == 'player':
            current_player = 'ai'
        else:
            current_player = 'player'

def deal_card_to_hand(hand):
    """Adds a card from the deck to the specified hand."""
    global deck
    if not deck:
        # If the deck is empty, reshuffle the discard pile
        if len(discard_pile) > 1:
            top_card = discard_pile.pop()
            deck = [card['info'] for card in discard_pile]
            random.shuffle(deck)
            discard_pile.clear()
            discard_pile.append(top_card)
        else:
            print("No more cards to draw.")
            return

    card_info = deck.pop(0)
    card_surface = create_card_surface(card_info)
    hand.append({'info': card_info, 'surface': card_surface, 'rect': card_surface.get_rect()})

def ai_play():
    """Logic for the AI player's turn."""
    global current_player, game_state, discard_pile, ai_hand

    # Find a playable card in the AI's hand
    playable_cards = [card for card in ai_hand if is_valid_play(card['info'])]
    
    if playable_cards:
        # Simple AI: play the first valid card
        card_to_play = playable_cards[0]
        
        # If it's a wild card, choose a color
        if card_to_play['info']['color'] == 'W':
            # AI chooses the most common color in its hand
            colors_in_hand = [c['info']['color'] for c in ai_hand if c['info']['color'] != 'W']
            if colors_in_hand:
                chosen_color = max(set(colors_in_hand), key=colors_in_hand.count)
            else: # No colored cards, pick a random one
                chosen_color = random.choice(list(CARD_COLORS_NAME.keys()))

            card_to_play['info']['wild_chosen_color'] = chosen_color
            card_to_play['surface'] = create_card_surface(card_to_play['info'])
        
        ai_hand.remove(card_to_play)
        discard_pile.append(card_to_play)
        apply_card_effect(card_to_play['info'])
        
        if not ai_hand:
            game_state = 'GAME_OVER'
            print("AI Wins!")
        else:
            next_turn()
    else:
        # No valid card, so the AI draws one and ends its turn
        deal_card_to_hand(ai_hand)
        next_turn()

def draw_player_hand():
    """
    Draws all the cards in the player's hand.
    """
    hand_x_start = (WINDOW_WIDTH - (len(players_hand) * (95 + 10))) / 2
    for i, card in enumerate(players_hand):
        card['rect'].topleft = (hand_x_start + i * (95 + 10), player_hand_y)
        screen.blit(card['surface'], card['rect'])

def draw_ai_hand():
    """
    Draws card backs for the AI's hand.
    """
    hand_x_start = (WINDOW_WIDTH - (len(ai_hand) * (95 + 10))) / 2
    for i in range(len(ai_hand)):
        card_back_surface = pygame.Surface((95, 140), pygame.SRCALPHA)
        pygame.draw.rect(card_back_surface, DARK_BLUE, (0, 0, 95, 140), border_radius=15)
        card_back_rect = card_back_surface.get_rect()
        card_back_rect.topleft = (hand_x_start + i * (95 + 10), 20)
        screen.blit(card_back_surface, card_back_rect)

def draw_wild_choice_ui():
    """Draws the UI for the player to choose a wild card color."""
    text_surface = font_large.render("Choose a color:", True, WHITE)
    text_rect = text_surface.get_rect(center=(center_x, center_y - 100))
    screen.blit(text_surface, text_rect)
    
    # Draw colored buttons
    button_y = center_y
    button_margin = 20
    button_width = 100
    colors = ['R', 'G', 'B', 'Y']
    total_width = len(colors) * (button_width + button_margin) - button_margin
    start_x = center_x - total_width // 2

    for i, color_name in enumerate(colors):
        color_rgb = CARD_COLORS_RGB[color_name]
        button_rect = pygame.Rect(start_x + i * (button_width + button_margin), button_y, button_width, button_width)
        pygame.draw.rect(screen, color_rgb, button_rect, border_radius=10)

def handle_wild_choice_click(mouse_pos):
    """Handles the player's click on a color choice for a wild card."""
    global game_state, players_hand, discard_pile
    
    button_y = center_y
    button_margin = 20
    button_width = 100
    colors = ['R', 'G', 'B', 'Y']
    total_width = len(colors) * (button_width + button_margin) - button_margin
    start_x = center_x - total_width // 2

    for i, color_name in enumerate(colors):
        button_rect = pygame.Rect(start_x + i * (button_width + button_margin), button_y, button_width, button_width)
        if button_rect.collidepoint(mouse_pos):
            played_card = discard_pile[-1]['info']
            played_card['wild_chosen_color'] = color_name
            # Re-create the surface with the chosen color
            discard_pile[-1]['surface'] = create_card_surface(played_card)
            game_state = 'PLAYING'
            
            # Apply any action effects of the wild card
            apply_card_effect(played_card)
            next_turn()
            return
            
# --- Main Game Loop ---
def main():
    global deck, game_state, card_to_deal, players_hand, ai_hand, discard_pile, current_player
    
    clock = pygame.time.Clock()
    
    deck = create_uno_deck()
    
    # Initial dealing phase
    deal_count = 0
    max_cards_to_deal = 7
    dealing_delay = 200 # milliseconds
    last_deal_time = pygame.time.get_ticks()
    
    while True:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if game_state == 'PLAYING' and current_player == 'player':
                if event.type == pygame.MOUSEBUTTONDOWN:
                    mouse_pos = event.pos
                    
                    # Check player's hand for card clicks
                    for i, card in enumerate(players_hand):
                        if card['rect'].collidepoint(mouse_pos) and is_valid_play(card['info']):
                            played_card = players_hand.pop(i)
                            discard_pile.append(played_card)
                            
                            # Check if the played card is a wild card
                            if played_card['info']['color'] == 'W':
                                game_state = 'WILD_CHOICE'
                                break
                            
                            # Apply card effect and move to next turn
                            apply_card_effect(played_card['info'])
                            
                            if not players_hand:
                                game_state = 'GAME_OVER'
                            else:
                                next_turn()
                            break
                    else: # If no card was clicked, check if player clicked the deck
                        deck_rect = pygame.Rect(center_x - 95 - 20, center_y - 140 // 2, 95, 140)
                        if deck_rect.collidepoint(mouse_pos):
                            deal_card_to_hand(players_hand)
                            next_turn()
                            
            elif game_state == 'WILD_CHOICE':
                if event.type == pygame.MOUSEBUTTONDOWN:
                    handle_wild_choice_click(event.pos)
        
        # --- Game State Logic ---
        
        # Dealing phase
        if game_state == 'DEALING':
            if deal_count < max_cards_to_deal:
                current_time = pygame.time.get_ticks()
                if (current_time - last_deal_time) > dealing_delay and card_to_deal is None:
                    # Deal to player first
                    if deal_count < max_cards_to_deal:
                        card_to_deal = deal_one_card('player', deal_count)
                        deal_count += 1
                        last_deal_time = current_time
                    else:
                        # Deal to AI next
                        card_to_deal = deal_one_card('ai', deal_count - max_cards_to_deal)
                        deal_count += 1
                        last_deal_time = current_time

            elif deal_count == max_cards_to_deal: # Initial discard pile card
                if not discard_pile:
                    first_card_info = deck.pop(0)
                    first_card_surface = create_card_surface(first_card_info)
                    discard_pile.append({'info': first_card_info, 'surface': first_card_surface, 'rect': first_card_surface.get_rect()})
                game_state = 'PLAYING'
                
            update_dealing_animation(players_hand if card_to_deal and card_to_deal['target_pos'][1] == player_hand_y else ai_hand)
            
        # Main playing loop
        elif game_state == 'PLAYING':
            if current_player == 'ai':
                time.sleep(1) # AI "thinking" delay
                ai_play()
                
            if game_state == 'GAME_OVER':
                pass # Wait for user to quit
            
        # --- Drawing elements ---
        screen.fill((26, 32, 44)) # Background color
        
        # Draw game components
        if game_state != 'WILD_CHOICE':
            # Deck
            deck_surface = pygame.Surface((95, 140), pygame.SRCALPHA)
            pygame.draw.rect(deck_surface, DARK_BLUE, (0, 0, 95, 140), border_radius=15)
            screen.blit(deck_surface, (center_x - 95 - 20, center_y - 140 // 2))

            # Discard pile
            if discard_pile:
                top_card = discard_pile[-1]
                top_card['rect'].center = (center_x + 95 // 2 + 20, center_y)
                screen.blit(top_card['surface'], top_card['rect'])
            
            draw_player_hand()
            draw_ai_hand()
            
            # Draw current player info
            player_text = font_small.render(f"Current Turn: {current_player.upper()}", True, WHITE)
            screen.blit(player_text, (10, 10))

        # Wild card choice UI takes over the screen
        if game_state == 'WILD_CHOICE':
            draw_wild_choice_ui()

        # Update the display
        pygame.display.flip()
        clock.tick(60)

# Run the main function
if __name__ == '__main__':
    main()
