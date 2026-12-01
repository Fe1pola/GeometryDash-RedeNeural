import pygame
from game.player import Player, PLAYING, DEAD, COMPLETED
from game.level import Level
from game.hud import Hud
from game.agent import Agent
import numpy as np
from neural_net import gann, brain, evolve, save, load, check_best_agent, load_best_agent
import pygad

pygame.init()

# Set janela propriedades
width = 1200
height = 800
window = pygame.display.set_mode((width, height))
pygame.display.set_caption("Zaaaamnn!!")
running = True
frames = pygame.time.Clock()
control_mode = "auto"
gen_mode = "manual"
render_mode = "visual"
training_mode = "champion"
gen_to_load = 270


#player = Player()
if training_mode == "new":
    agents = [Agent(network) for network in gann.population_networks]
    gen = 1
elif training_mode == "load":
    agents = load(gen_to_load)
    if agents is None:
        print("Não deu fi")
        agents = [Agent(network) for network in gann.population_networks]
        gen = 1
    else:
        gen = gen_to_load
elif training_mode == "champion":
    best_agent = load_best_agent()
    if best_agent is None:
        print("God is dead")
        pygame.quit()
        raise SystemExit
    agents = [best_agent]
    gen = -1

# Set ambiente propriedades
mapname = "level1.json"
level = Level(width, height, mapname)
hud = Hud()
font = pygame.font.Font(None, 28)
FPS = 180
FPS_LIST = [1, 10, 30, 60, 120, 180]
FPS_POSIÇÃO = 3

gen_ended = False

def next_gen():
    global agents, gen, gen_ended
    new_pop = np.array(evolve(agents))

    pop_matrix = pygad.gann.population_as_matrices(population_networks = gann.population_networks, population_vectors = new_pop)
    gann.update_population_trained_weights(population_trained_weights = pop_matrix)

    agents = [Agent(network) for network in gann.population_networks]
    level.reset()
    gen += 1
    gen_ended = False
    print(f"\nIniciando geração {gen}")


while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        #Reset
        if event.type == pygame.KEYDOWN and event.key == pygame.K_r:
            if gen_ended and gen_mode == "manual":
                next_gen()

        # Modos
        if event.type == pygame.KEYDOWN and event.key == pygame.K_v:
            if control_mode == "manual":
                control_mode = "auto"
            elif control_mode == "auto":
                control_mode = "manual"

        if event.type == pygame.KEYDOWN and event.key == pygame.K_w:
            if render_mode == "visual":
                render_mode = "headless"
            else:
                render_mode =  "visual"

        if event.type == pygame.KEYDOWN and event.key == pygame.K_g:
            if gen_mode == "manual":
                gen_mode = "auto"
            elif gen_mode == "auto":
                gen_mode = "manual"

        if event.type == pygame.KEYDOWN and event.key == pygame.K_LEFT:
            if FPS_POSIÇÃO > 0:
                FPS_POSIÇÃO -= 1
            FPS = FPS_LIST[FPS_POSIÇÃO]
        elif event.type == pygame.KEYDOWN and event.key == pygame.K_RIGHT:
            if FPS_POSIÇÃO < 5:
                FPS_POSIÇÃO += 1
            FPS = FPS_LIST[FPS_POSIÇÃO]

    # Auto evo
    if gen_ended and gen_mode == "auto":
        next_gen()

    # Controles
    alive_agents = [a for a in agents if a.alive]
    if alive_agents:
        display_agent = max(alive_agents, key = lambda a: a.player.highscore)
    else:
        display_agent = max(agents, key = lambda a: a.player.highscore)

    training_agents = [
        agent for agent in agents
        if agent.alive and agent.player.states == PLAYING
    ]

    keys = pygame.key.get_pressed()
    mouseb = pygame.mouse.get_pressed()
    jump_held = (keys[pygame.K_SPACE] or mouseb[0])

    for agent in training_agents:
        player = agent.player

        if control_mode == "manual":  
            if jump_held:
                player.jump()

        elif control_mode == "auto":
            predict = brain(agent.network, player, level)
            agent.predict = float(predict)
            #if agent is display_agent:
                #print("Entradas:", player.neural_inputs(level))
                #print("Saída:", agent.predict)
                #print("---------------------")
            jump_signal = predict >= 0.5
            if jump_signal and not agent.jump_signal:
                player.jump()
            agent.jump_signal = jump_signal

        #Condicionais player
        # Velocidade do jogador e gravidade
        player.onground = False
        player.move()
        player.updategravity()

        #Colisão com objetos
        player.collision(level)

        if player.states == DEAD:
            agent.alive = False
            agent.fitness = player.get_progress(level.finish)
        elif player.worldx >= level.finish:
            player.states = COMPLETED
            player.register_result(100)
            agent.alive = False
            agent.fitness = 100
            player.lasthighscore = player.highscore

    # Termino aqui fi
    if not gen_ended and all(not agent.alive for agent in agents):
        gen_ended = True
        best_agent = max(agents, key = lambda a: a.fitness)
        average_fit = sum(agent.fitness for agent in agents) / len(agents)
        print(f"\nGeração   {gen} encerrada")
        print(f"Melhor fitness: {best_agent.fitness}")
        print(f"Fitness médio: {average_fit:.2f}")
        save(agents, gen)
        check_best_agent(agents, gen)

    if training_agents:
        level.scroll(training_agents[0].player.spdx)
        for agent in agents:
            if not agent.alive:
                agent.player.rect.x -= training_agents[0].player.spdx
    level.update_sensor_hitbox(1200, 200)

    window.fill(pygame.Color("black"))
    display_player = display_agent.player

    # Renders
    if render_mode == "visual":
        level.draw(window)
        for agent in agents:
            player = agent.player
            player.draw(window, level.scroll_offset)

        if display_agent.alive:
            for endpoint in display_player.get_sensor_end(level):
                pygame.draw.line(window, pygame.Color("white"), display_player.rect.midright, endpoint, 2)

    #Mostrar progresso
    hud.draw(window, display_player, level)
    fps = frames.get_fps()
    fps_text = font.render(f"FPS: {fps:.1f}", True, pygame.Color("white"))
    fps_target_text = font.render(f"FPS Alvo: {FPS}", True, pygame.Color("white"))
    if training_mode == "champion":
        gen_text = font.render("Modo GOAT", True, pygame.Color("white"))
    else:
        gen_text = font.render(f"Geração atual: {gen}", True, pygame.Color("white"))
    brain_text = font.render(f"Saída melhor agente: {display_agent.predict:.4f}", True, pygame.Color("white"))
    window.blit(fps_text, (width - 280, 20))
    window.blit(fps_target_text, (width - 280, 40))
    window.blit(gen_text, (width - 280, 100))
    window.blit(brain_text, (width - 280, 120))

    # Modos
    control_mode_text = font.render(f"Controle: {control_mode}", True, pygame.Color("white"))
    gen_mode_text = font.render(f"Reset geração: {gen_mode}", True, pygame.Color("white"))
    window.blit(control_mode_text, (width - 280, 60))
    window.blit(gen_mode_text, (width - 280, 80))

    # Frame updates
    pygame.display.flip()
    if render_mode == "visual":
        frames.tick(FPS)

pygame.quit()