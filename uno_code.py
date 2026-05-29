
import pygame
import sys
import random
import os

# Initialize Pygame
pygame.init()

# Set up the window dimensions
WINDOW_WIDTH = 1000
WINDOW_HEIGHT = 700
MIDDLE = (500, 350)
screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
center_x = 1000 // 2  # 500
center_y = 700 // 2   # 350

uno_card_font = pygame.Rect((200, 400, 95, 140))
rect_x = center_x - (uno_card_font.width // 2)
rect_y = center_y - (uno_card_font.height // 2)

# Set the window title
pygame.display.set_caption("Uno")
def load_img_dir(image_directory):
    loaded_images = {}
    for filename in os.listdir(image_directory):
        if filename.endswith(".jpg"):
            full_path = os.path.join(image_directory, filename)
            try:
                loaded_images[filename] = pygame.image.load(full_path).convert_alpha()
            except pygame.error as e:
                print(f"Could not load image {full_path}: {e}")
    return loaded_images


#loads images 
all_images = load_img_dir('/home/marycramer12/pygamecode.py/images')

uno_bg = pygame.image.load('/home/marycramer12/Projects/.vscode/bg_uno.jpg')
uno_bg_load = pygame.transform.scale(uno_bg, (WINDOW_WIDTH, WINDOW_HEIGHT))
#sets the colors for easier acess
R = (255, 0, 0)
G = (0, 255, 0)
B = (0, 0, 255)
Y = (255, 255, 0)
Black = (0, 0, 0)

colors = ['R', 'G', 'Y', 'B']
face_val = ['1 ', '2', '3', '4', '5', '6', '7', '8', '9', 's', 'd', 'r']

def create_uno_deck():
    """creates a 108 card uno deck"""
    deck = []
    for color in colors:
        #adds ww or wild card
        deck.append('ww')
        # adds wd or wild draw 4
        deck.append('wd')
        # adds 0
        deck.append(color + str(0))
            #repeats 2 times adds all of the face values 
        for i in range(1, 3):
            for val in face_val:
                val_1 = color + val
                deck.append(val_1)

    #print(deck,len(deck))\n
    #use the function as a deck
    return deck


def wait(time):
    pygame.time.delay(time)


deck = create_uno_deck()
random.shuffle(deck)

test = pygame.Rect((100, 100, 80, 100))

def draw_card(_card, x, y, file):
    """Draws a card or image surface
    
    Args:
        _card (pygame.surface): the surface to draw.
        x,y (int):  coordinates
        file (bool): adds jpg to the end if it is a file in all_images
    """
    if file:
        _card = all_images[_card + '.jpg']
    _card = pygame.transform.scale(_card, (95, 140))
    mask = pygame.Surface(_card.get_size(), pygame.SRCALPHA)
    pygame.draw.rect(mask, (255, 255, 255), (0, 0, *_card.get_size()), border_radius=15)
    _card.blit(mask, (0, 0), special_flags=pygame.BLEND_RGBA_MIN)
    
    return _card

def change_color(_card, new_color):
    """
    Changes all pixels in a "red" range on a surface to a new color.
    
    Args:
        _card (pygame.Surface): The surface to modify.
        new_color (tuple): The new color to apply as an RGB tuple.
    """
    # The new, more flexible approach
    for x in range(_card.get_width()):
        for y in range(_card.get_height()):
            r, g, b, _ = _card.get_at((x, y))
            # Check if the pixel is "red enough" by checking if R is high and G and B are low
            if r > 150 and g < 100 and b < 100:
                _card.set_at((x, y), new_color)


               
def move(_img, tar_x, tar_y):
    _card =_img.get_rect(center=(rect_x, rect_y))

    if _card.x < tar_x:
        X= 1
    elif _card.x > tar_x:
        X=-1 
    if _card.y < tar_y:
        Y = 1
    elif _card.y > tar_y:
        Y= -1
    while _card.x != tar_x and _card.y != tar_y:
        _card.x += X
        _card.y += Y
        draw_card(_img, _card.x, _card.y, False)
        wait(1000)
        
    
skip_card_image = all_images['Skip.jpg'].copy()
change_color(skip_card_image, G)  
skip = skip_card_image.get_rect(center=(rect_x, rect_y))




def deal_hands():
    hand = deck[0]
    print(hand)
    del deck[ :7]
    print(deck)
    for val in hand:
        _uno = draw_card('uno', rect_x, rect_y, True)
        rect_uno = _uno.get_rect(center=(rect_x, rect_y))
        screen.blit(_uno, rect_uno)
        while rect_uno.y != 800:
            rect_uno.y += 1
            wait(1000)
            screen.blit(_uno, rect_uno)
        
        
    
# Game loop
running = True

# Create a copy of the image and change its color just once, outside the loop
# This is the correct way to do it.


while running:
    # Event handling
    for event in pygame.event.get():
        if event.type == pygame.QUIT:  # If the user clicks the close button
            running = False
    
    screen.blit(uno_bg_load, (0,0))
    
    #function that sets the center uno card
    
    draw_card('uno',rect_x, rect_y, True)

    #move(skip_card_image, 600, 800)
    # Blit the already-changed image to the screen
    #screen.blit(skip_card_image, (100, 100))
   

    deal_hands()
    #draw_card(skip_card_image, skip.x, skip.y, False)


    
    
    # Update the display
    pygame.display.flip()

# Quit Pygame
pygame.quit()
sys.exit()

