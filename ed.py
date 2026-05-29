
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
pygame.display.display.set_caption("Uno")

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
font_uno_text = pygame.font.Font(None, 72)

# --- Colors and Card Data ---
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
DARK_BLUE = (30, 58, 138)  # Card back color

CARD_COLORS_RGB = {'R': RED, 'G': GREEN, 'B': BLUE, 'Y': YELLOW, 'W': BLACK}
CARD_COLORS_NAME = {'R': 'Red', 'G': 'Green', 'B': 'Blue', 'Y': 'Yellow'}

# --- Asset and Core Game Functions ---

# Define the path to the card assets folder
CARD_ASSET_PATH = 'images'

def load_card_image(card_info):
    """
    Loads and returns a scaled card image surface from the assets folder.
    This function replaces the dynamic creation from the previous version.
    """
    card_value = card_info['value']
    card_color = card_info['color']
    
    # Construct the filename based on card info
    filename = ''
    if card_color == 'W':
        if card_value == 'ww':
            filename = 'wild.png'
        elif card_value == 'wd':
            filename = 'wild_draw4.png'
    else:
        filename = f"{card_color}{card_value}.png"

    file_path = os.path.join(CARD_ASSET_PATH, filename)
    
    try:
        image = pygame.image.load(file_path).convert_alpha()
        # Scale the image to a standard size for consistency
        image = pygame.transform.scale(image, (95, 140))
        return image
    except pygame.error:
        print(f"Error loading image: {file_path}")
        # Fallback to dynamically created card if image not found
        return create_card_surface_fallback(card_info)

def load_card_back_image():
    """Loads and returns the card back image."""
    file_path = os.path.join(CARD_ASSET_PATH, 'back.png')
    try:
        image = pygame.image.load(file_path).convert_alpha()
        image = pygame.transform.scale(image, (95, 140))
        return image
    except pygame.error:
        print(f"Error loading card back image: {file_path}")
        # Fallback to a plain colored rectangle
        card_back_surface = pygame.Surface((95, 140), pygame.SRCALPHA)
        pygame.draw.rect(card_back_surface, DARK_BLUE, (0, 0, 95, 140), border_radius=15)
        return card_back_surface

# Fallback function to create a card surface if image loading fails
def create_card_surface_fallback(card_info):
    """
    Creates a basic card surface as a fallback.
    """
    card_value = card_info['value']
    card_color = card_info['color']
    
    surface = pygame.Surface((95, 140), pygame.SRCALPHA)
    
    # Determine background and text colors
    if 'wild_chosen_color' in card_info and card_info['wild_chosen_color'] is not None:
        bg_color = CARD_COLORS_RGB[card_info['wild_chosen_color']]
        text_color = BLACK
    elif card_color == 'W':
        bg_color = BLACK
        text_color = WHITE
    else:
        bg_color = CARD_COLORS_RGB[card_color]
        text_color = BLACK
        
    pygame.draw.rect(surface, bg_color, (0, 0, 95, 140), border_radius=15)
    pygame.draw.rect(surface, WHITE, (0, 0, 95, 140), width=2, border_radius=15)
    
    display_text = card_value.upper()
    if card_value == 's': display_text = 'SKIP'
    if card_value == 'd': display_text = '+2'
    if card_value == 'r': display_text = 'REV'
    if card_value == 'ww': display_text = 'WILD'
    if card_value == 'wd': display_text = '+4'

    text_surface = font_small.render(display_text, True, text_color)
    text_rect = text_surface.get_rect(center=(95 // 2, 140 // 2))
    surface.blit(text_surface, text_rect)
    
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
    
    # Pre-load all card surfaces to avoid re-loading during the game loop
    for card in deck:
        card['surface'] = load_card_image(card)
        card['rect'] = card['surface'].get_rect()
    
    return deck

def is_valid_play(card_info_to_play):
    """Checks if a card can be played on the top card of the discard pile."""
    if not discard_pile:
        return True
    
    top_card = discard_pile[-1]
    top_card_info = top_card['info']
    
    # A wild card is always a valid play
    if card_info_to_play['color'] == 'W':
        return True
    
    # Check against the wild card's chosen color, if applicable
    top_color = top_card_info.get('wild_chosen_color', top_card_info['color'])
    
    return card_info_to_play['color'] == top_color or card_info_to_play['value'] == top_card_info['value']

def apply_card_effect(card_info):
    """Applies the effect of a special card."""
    global current_player, direction, game_state

    if card_info['value'] == 'r': # Reverse
        direction *= -1
    elif card_info['value'] == 's': # Skip
        # In a 2-player game, a skip means the current player gets to go again
        pass 
    elif card_info['value'] == 'd': # Draw Two
        next_player_hand = ai_hand if current_player == 'player' else players_hand
        for _ in range(2):
            deal_card_to_hand(next_player_hand)
        # In a 2-player game, draw2 means the current player gets to go again
        pass
    elif card_info['value'] == 'wd': # Wild Draw 4
        next_player_hand = ai_hand if current_player == 'player' else players_hand
        for _ in range(4):
            deal_card_to_hand(next_player_hand)
        # In a 2-player game, wild draw 4 means the current player gets to go again
        pass
        
def next_turn():
    """Switches the turn to the next player."""
    global current_player, direction
    if current_player == 'player':
        current_player = 'ai'
    else:
        current_player = 'player'

def deal_card_to_hand(hand):
    """Adds a card from the deck to the specified hand."""
    global deck
    if not deck:
        if len(discard_pile) > 1:
            top_card = discard_pile.pop()
            # We need to deep copy the cards to avoid modifying them in the deck
            deck = [c for c in discard_pile]
            random.shuffle(deck)
            discard_pile.clear()
            discard_pile.append(top_card)
        else:
            return

    card_to_add = deck.pop(0)
    hand.append(card_to_add)

def ai_play():
    """Logic for the AI player's turn with improved strategy."""
    global current_player, game_state, discard_pile, ai_hand

    # Find playable cards
    playable_cards = [card for card in ai_hand if is_valid_play(card['info'])]
    
    if playable_cards:
        # Sort cards by preference: wild cards last, then action cards, then normal cards
        playable_cards.sort(key=lambda card: (
            1 if card['info']['color'] == 'W' else 0,
            1 if card['info']['value'] in ['s', 'd', 'r'] else 0,
            0
        ))
        
        card_to_play = playable_cards[0]

        # If it's a wild card, choose a color
        if card_to_play['info']['color'] == 'W':
            colors_in_hand = [c['info']['color'] for c in ai_hand if c['info']['color'] != 'W']
            if colors_in_hand:
                chosen_color = max(set(colors_in_hand), key=colors_in_hand.count)
            else:
                chosen_color = random.choice(list(CARD_COLORS_NAME.keys()))

            card_to_play['info']['wild_chosen_color'] = chosen_color
            card_to_play['surface'] = create_card_surface_fallback(card_to_play['info'])
        
        ai_hand.remove(card_to_play)
        discard_pile.append(card_to_play)
        apply_card_effect(card_to_play['info'])
        
        if not ai_hand:
            game_state = 'GAME_OVER'
        else:
            # Skip/Draw2/Wild Draw4 cards give the current player another turn in a 2-player game
            if card_to_play['info']['value'] not in ['s', 'd', 'wd']:
                next_turn()
    else:
        # No valid card, so the AI draws one
        deal_card_to_hand(ai_hand)
        next_turn()

def draw_player_hand():
    """Draws all the cards in the player's hand."""
    hand_x_start = (WINDOW_WIDTH - (len(players_hand) * (95 + 10))) / 2
    for i, card in enumerate(players_hand):
        card['rect'].topleft = (hand_x_start + i * (95 + 10), player_hand_y)
        screen.blit(card['surface'], card['rect'])

def draw_ai_hand(card_back_surface):
    """Draws card backs for the AI's hand."""
    hand_x_start = (WINDOW_WIDTH - (len(ai_hand) * (95 + 10))) / 2
    for i in range(len(ai_hand)):
        card_back_rect = card_back_surface.get_rect()
        card_back_rect.topleft = (hand_x_start + i * (95 + 10), 20)
        screen.blit(card_back_surface, card_back_rect)

def draw_wild_choice_ui():
    """Draws the UI for the player to choose a wild card color."""
    text_surface = font_large.render("Choose a color:", True, WHITE)
    text_rect = text_surface.get_rect(center=(center_x, center_y - 100))
    screen.blit(text_surface, text_rect)
    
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
            discard_pile[-1]['surface'] = create_card_surface_fallback(played_card)
            game_state = 'PLAYING'
            
            # Apply any action effects of the wild card
            apply_card_effect(played_card)
            
            if played_card['value'] not in ['s', 'd', 'wd']:
                next_turn()
            return

def deal_one_card(hand_to_deal_to, card_index_in_hand):
    """Sets up a single card to be dealt and animated to a hand."""
    global deck
    if deck:
        card_info = deck.pop(0)['info']
        card_surface = load_card_image(card_info)
        
        start_rect = card_surface.get_rect(center=(center_x, center_y))
        
        if hand_to_deal_to == 'player':
            target_x = 100 + card_index_in_hand * 100
            target_y = player_hand_y
        else: # AI hand
            target_x = 100 + card_index_in_hand * 100
            target_y = 20
            
        return {
            'info': card_info,
            'surface': card_surface,
            'rect': start_rect,
            'target_pos': (target_x, target_y),
            'speed': 10
        }
    return None

def update_dealing_animation(hand):
    """Updates the position of the card being dealt each frame."""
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
            
def draw_game_over(message):
    """Draws the game over message on the screen."""
    text_surface = font_large.render(message, True, WHITE)
    text_rect = text_surface.get_rect(center=(center_x, center_y))
    screen.blit(text_surface, text_rect)
    
# --- Main Game Loop ---
def main():
    global deck, game_state, card_to_deal, players_hand, ai_hand, discard_pile, current_player
    
    clock = pygame.time.Clock()
    
    deck = create_uno_deck()
    card_back_surface = load_card_back_image()
    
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
                    
                    card_played = False
                    
                    # Check player's hand for card clicks
                    for i, card in enumerate(players_hand):
                        if card['rect'].collidepoint(mouse_pos) and is_valid_play(card['info']):
                            played_card = players_hand.pop(i)
                            discard_pile.append(played_card)
                            
                            if played_card['info']['color'] == 'W':
                                game_state = 'WILD_CHOICE'
                            else:
                                apply_card_effect(played_card['info'])
                                if played_card['info']['value'] not in ['s', 'd', 'wd']:
                                    next_turn()

                            card_played = True
                            break
                    
                    if card_played:
                        if not players_hand:
                            game_state = 'GAME_OVER'
                            
                    else: # If no card was clicked, check if player clicked the deck
                        deck_rect = pygame.Rect(center_x - 95 - 20, center_y - 140 // 2, 95, 140)
                        if deck_rect.collidepoint(mouse_pos):
                            deal_card_to_hand(players_hand)
                            next_turn()
                            
            elif game_state == 'WILD_CHOICE':
                if event.type == pygame.MOUSEBUTTONDOWN:
                    handle_wild_choice_click(event.pos)
        
        # --- Game State Logic ---
        
        if game_state == 'DEALING':
            if deal_count < max_cards_to_deal * 2:
                current_time = pygame.time.get_ticks()
                if (current_time - last_deal_time) > dealing_delay and card_to_deal is None:
                    hand_to_deal_to = 'player' if deal_count % 2 == 0 else 'ai'
                    card_to_deal = deal_one_card(hand_to_deal_to, deal_count // 2)
                    deal_count += 1
                    last_deal_time = current_time
            elif deal_count == max_cards_to_deal * 2 and card_to_deal is None:
                if not discard_pile:
                    first_card = deck.pop(0)
                    while first_card['info']['color'] == 'W':
                        deck.append(first_card)
                        random.shuffle(deck)
                        first_card = deck.pop(0)

                    discard_pile.append(first_card)
                game_state = 'PLAYING'
                
            update_dealing_animation(players_hand if card_to_deal and card_to_deal['target_pos'][1] == player_hand_y else ai_hand)
            
        elif game_state == 'PLAYING':
            if current_player == 'ai':
                time.sleep(1) # AI "thinking" delay
                ai_play()
                
        # --- Drawing elements ---
        screen.fill((26, 32, 44))
        
        if game_state != 'WILD_CHOICE' and game_state != 'GAME_OVER':
            # Deck
            deck_rect = card_back_surface.get_rect(center=(center_x - 95 - 20, center_y))
            screen.blit(card_back_surface, deck_rect)

            # Discard pile
            if discard_pile:
                top_card = discard_pile[-1]
                top_card['rect'].center = (center_x + 95 // 2 + 20, center_y)
                screen.blit(top_card['surface'], top_card['rect'])
            
            draw_player_hand()
            draw_ai_hand(card_back_surface)
            
            player_text = font_small.render(f"Current Turn: {current_player.upper()}", True, WHITE)
            screen.blit(player_text, (10, 10))

        if game_state == 'WILD_CHOICE':
            draw_wild_choice_ui()
        
        if game_state == 'GAME_OVER':
            message = "You Win!" if not players_hand else "AI Wins!"
            draw_game_over(message)

        pygame.display.flip()
        clock.tick(60)

# Run the main function
if __name__ == '__main__':
    main()
