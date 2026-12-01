import pygad.gann
import pygad.nn
import numpy as np
import random
from game.agent import Agent
import os
from pathlib import Path

base_directory = Path(__file__).resolve().parent
gen_directory = base_directory / "generations"
gen_directory.mkdir(exist_ok = True)

n_inputs = 24
population_size = 50

gann = pygad.gann.GANN(
    num_solutions = population_size,
    num_neurons_input = n_inputs,
    num_neurons_hidden_layers = [8],
    num_neurons_output = 1,
    hidden_activations = ["relu"],
    output_activation = "sigmoid"
)

pop_vectors = pygad.gann.population_as_vectors(population_networks=gann.population_networks)

def brain(network, player, level):
    inputs = player.neural_inputs(level)
    inputs = np.asarray([inputs], dtype = np.float64)
    predict = pygad.nn.predict(last_layer = network, data_inputs = inputs, problem_type = "regression")
    return predict[0][0]

def selection(agents, tournament_size = 5):
    contestants = random.sample(agents, tournament_size)
    winner= max(contestants, key = lambda agent: agent.fitness)
    return winner

def elitism(agents, elite_size = 3):
    sorted_agents = sorted(agents, key = lambda agent: agent.fitness, reverse = True)
    elites = sorted_agents[:elite_size]
    return elites

def crossover(parent1, parent2):
    mask = np.random.randint(0, 2, size = parent1.shape)
    child = np.where(mask == 0, parent1, parent2)
    return child

def mutation(chromossomosfelizes, mutation_rate = 0.15, mutation_strength = 0.2):
    mutated = chromossomosfelizes.copy()
    mask = np.random.random(size = mutated.shape) < mutation_rate
    mutations = np.random.normal(0, mutation_strength, size = mutated.shape)
    mutated[mask] += mutations[mask]
    return mutated

def evolve(agents, elite_size = 2):
    chromossomostristes = {}

    for agent in agents:
        chromossomostristes[id(agent)] = pygad.nn.layers_weights_as_vector(last_layer = agent.network, initial = False)

    elites = elitism(agents, elite_size)
    new_pop = []

    for agent in elites:
        new_pop.append(chromossomostristes[id(agent)].copy())

    while len(new_pop) < len(agents):
        parent1 = selection(agents)
        parent2 = selection(agents)
        vector1 = chromossomostristes[id(parent1)]
        vector2 = chromossomostristes[id(parent2)]
        child = crossover(vector1, vector2)
        child = mutation(child)
        new_pop.append(child)

    return new_pop

def save(agents, gen):
    filepath = gen_directory / f"generation_{gen:03d}.npz"
    pop = np.array([pygad.nn.layers_weights_as_vector(last_layer = agent.network, initial = False) for agent in agents])
    fitness = np.array([agent.fitness for agent in agents])
    best_index = np.argmax(fitness)

    np.savez_compressed(
        filepath,
        gen = gen,
        pop = pop,
        fitness = fitness,
        best_fitness = fitness[best_index],
        average_fitness = np.mean(fitness)
    )
    print(f"Geração {gen} salva!")

def save_best_agent(agent, gen):
    filepath = gen_directory / f"best_agent.npz"
    brain = pygad.nn.layers_weights_as_vector(last_layer = agent.network, initial = False)
    np.savez_compressed(
        filepath,
        brain = brain,
        fitness = agent.fitness,
        gen = gen
    )
    print(f"Novo recorde máximo. Pontuação: {agent.fitness:.4f} (Geração {gen})")

def check_best_agent(agents, gen):
    filepath = gen_directory / f"best_agent.npz"
    best_agent = max(agents, key = lambda agent: agent.fitness)
    if not filepath.exists():
        save_best_agent(best_agent, gen)
        return
    with np.load(filepath) as data:
        best_fitness = float(data["fitness"])
    if best_agent.fitness > best_fitness:
        save_best_agent(best_agent, gen)

def load(gen):
    filepath = gen_directory / f"generation_{gen:03d}.npz"
    if not filepath.exists():
        print(f"Geração {gen} não encontrada")
        return None

    with np.load(filepath) as data:    
        pop = data["pop"]
        fitness = data["fitness"]

    pop_matrix = pygad.gann.population_as_matrices(population_networks = gann.population_networks, population_vectors = pop)
    gann.update_population_trained_weights(population_trained_weights = pop_matrix)

    agents = [Agent(network) for network in gann.population_networks]
    for agent, fit in zip(agents, fitness):
        agent.fitness = float(fit)
    print(f"Geração {gen} carregada")
    return agents

def load_best_agent():
    filepath = gen_directory / "best_agent.npz"
    if not filepath.exists():
        print("Nooop")
        return None

    with np.load(filepath) as data:
        agent_vector = data["brain"]
        fitness = float(data["fitness"])
        gen = int(data["gen"])
    
    pop_matrix = pygad.gann.population_as_matrices(population_networks = gann.population_networks[:1], population_vectors = np.array([agent_vector]))
    network = gann.population_networks[0]
    layer = network
    for weights in reversed(pop_matrix[0]):
        layer.trained_weights = weights
        layer = layer.previous_layer
    agent = Agent(network)
    agent.fitness = fitness
    print("The GOAT is here")
    print(f"Origem: {gen}")
    print(f"Pontuação: {fitness:.4f}")
    return agent