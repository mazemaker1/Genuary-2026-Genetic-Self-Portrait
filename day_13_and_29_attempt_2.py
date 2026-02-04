''' Self Portrait and Evolution/Mutation'''

import random
import copy
import PIL
import matplotlib.pyplot as plt
import numpy as np
from video_helpers import *

generation_size = 20    # must be divisible by 2
n_generations = 2000
mutation_prob = 0.01
mutation_dist = 1000
rectangles_per_artist = 400
weight_per_rectangle = 4

pic_file = 'day_13_base_image.jpg'
resolution_reduction = 25


color = (0,0,0,0.05)
bg_color = 'beige'
border = 0.25

show_outline = False
lineweight = 1

framerate = 4
show_every_n_frames = 20

output_file = 'results day 13 and 29/beige no outline longer run'
frame_location = 'day 13 image storage'

seed = None

def main():
    global width, height, mutation_neighbors_x, mutation_neighbors_y, ideal_grid, shown_artists, current_generation, bests, current_image_number
    current_image_number = 0

    # Seed the RNG.
    if seed is None:
        used_seed = random_seed()
    else:
        used_seed = seed
    random.seed(used_seed)
    print(f'seed: {used_seed}')

    ideal_grid = get_grid_from_pic()
    width, height = ideal_grid.shape
##    setup_plot()

    mutation_neighbors_x = {}
    mutation_neighbors_y = {}
    for x in range(width):
        mutation_neighbors_x[x] = range(max([0, x - mutation_dist]), min([width, x + mutation_dist + 1]))
    for y in range(height):
        mutation_neighbors_y[y] = range(max([0, y - mutation_dist]), min([height, y + mutation_dist + 1]))
    
    current_generation = [Artist() for _ in range(generation_size)]
    shown_artists = []
    for artist in current_generation:
        artist.randomize()
    sort_by_fitness(current_generation)

    bests = []
    for i in range(n_generations + 1):
        print(i)
        print(get_fitness(current_generation[0]))
        best_artist = current_generation[0]
        bests.append(best_artist)
        if i % show_every_n_frames == 0:
            show_best()
            save_frame()
            plt.close()
            shown_artists.append(best_artist)

        current_generation = breed(current_generation)
        sort_by_fitness(current_generation)

    make_video_from_saved_pics(frame_location, output_file, framerate = framerate, last_frame_hold = framerate//2)
    show_best()

def random_seed():
    letters = random.choices('abcdefghijklmnopqrstuvwxyz', k = 10)
    seed = ''.join(letters)
    return seed

def get_grid_from_pic():
    pic = PIL.Image.open(pic_file)
    pic = pic.convert('L').reduce(resolution_reduction)  # convert pic to greyscale
    grid = 255 - np.array(pic)  # make bright values low and dark values high
    return np.rot90(grid, k = 3)

class Artist:
    def __init__(self):
        self.rectangles = []

    def randomize(self):
        for _ in range(rectangles_per_artist):
            x1 = random.randrange(0, width)
            x2 = random.randrange(0, width)
            y1 = random.randrange(0, height)
            y2 = random.randrange(0, height)
            self.rectangles.append([(x1, y1), (x2, y2)])

    def mutate(self):
        for i, rect in enumerate(self.rectangles):
            if random.random() < mutation_prob:
                mutated_corner = random.randrange(0, 2)
                x, y = rect[mutated_corner]
                x = random.choice(mutation_neighbors_x[x])
                y = random.choice(mutation_neighbors_y[y])
                rect[mutated_corner] = (x,y)

def sort_by_fitness(generation):
    ''' sorts in place'''
    generation.sort(key = get_fitness, reverse = True)
##    print([get_fitness(a) for a in generation])
    assert get_fitness(generation[0]) > get_fitness(generation[-1])

def get_fitness(artist):
    grid = np.zeros((width, height), dtype = int)
##    rectangles_archive = copy.deepcopy(artist.rectangles)
    for corner_1, corner_2 in artist.rectangles:
        x1,y1 = corner_1
        x2,y2 = corner_2
        x1,x2 = sorted([x1,x2])
        y1,y2 = sorted([y1,y2])
        for x in range(x1, x2+1):
            for y in range(y1, y2+1):
                grid[x,y] += weight_per_rectangle
    result = -np.sum(np.abs(grid - ideal_grid))
##    assert artist.rectangles == rectangles_archive
    return result

def breed(generation):
    parents = generation[:generation_size//2]
##    rectangles_archive = copy.deepcopy(parents[0].rectangles)
##    assert get_fitness(generation[0]) > get_fitness(generation[-1])
    new_generation = []
    for i in range(-1, len(parents)-1, 2):
        parent_1 = parents[i]
        parent_2 = parents[i+1]

        child_1 = Artist()
        child_2 = Artist()

        gene_shuffle = [True] * (rectangles_per_artist // 2) + [False] * (rectangles_per_artist - rectangles_per_artist // 2)
        random.shuffle(gene_shuffle)

        child_1.rectangles = [rect_1[:] if match_parent else rect_2[:] for rect_1, rect_2, match_parent in zip(parent_1.rectangles, parent_2.rectangles, gene_shuffle)]
        child_2.rectangles = [rect_2[:] if match_parent else rect_1[:] for rect_1, rect_2, match_parent in zip(parent_1.rectangles, parent_2.rectangles, gene_shuffle)]

        child_1.mutate()
        child_2.mutate()

        new_generation.append(child_1)
        new_generation.append(child_2)

    new_generation += parents
##    assert parents[0].rectangles == rectangles_archive

    return new_generation


def setup_plot():
    global fig, ax
    fig = plt.figure()                                                          # set up the matplotlib figure
    ax = plt.Axes(fig, [0,0,1,1])
    ax.set_aspect(1)
    ax.set_axis_off()                                                           # turn off the axes
    fig.add_axes(ax)
    ax.margins(0,0)
    x_limits = [-0.5 - border, width - 0.5 + border]
    y_limits = [-0.5 - border, height - 0.5 + border]
    plt.xlim(x_limits)
    plt.ylim(y_limits)

    # fill background
    x = [x_limits[0], x_limits[1], x_limits[1], x_limits[0]]
    y = [y_limits[0], y_limits[0], y_limits[1], y_limits[1]]
    ax.fill(x, y, color = bg_color)

def plot(artist):
    for corner_1, corner_2 in artist.rectangles:
        x1, y1 = corner_1
        x2, y2 = corner_2
        x_min, x_max = sorted([x1, x2])
        y_min, y_max = sorted([y1, y2])
        x_min -= 0.5
        x_max += 0.5
        y_min -= 0.5
        y_max += 0.5
        x = [x_min, x_max, x_max, x_min, x_min]
        y = [y_min, y_min, y_max, y_max, y_min]
        ax.fill(x, y, color = color, lw = 0)
        if show_outline:
            ax.plot(x, y, color = 'k', lw = lineweight)

def save_frame():
    global current_image_number
    current_image_number += 1
    image_name = '0'*(5 - len(str(current_image_number))) + str(current_image_number)
    save(image_name, save_folder = frame_location)

def save(filename, save_folder = 'results day 13 and 29'):
    ax.figure.savefig(f'{save_folder}/{filename}.png', bbox_inches = 'tight', pad_inches = 0, dpi = 300)


def show_best():
    best = current_generation[0]
    setup_plot()
    plot(best)
    plt.show(block = False)


if __name__ == '__main__':
    main()










    
