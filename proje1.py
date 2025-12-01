import matplotlib
try:
    matplotlib.use('TkAgg')
except:
    pass 

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.animation import FuncAnimation

NUM_HOUSES = 30       
CITY_SIZE = 100       
LEARNING_RATE = 0.5   

np.random.seed(42)
house_pos = np.random.rand(NUM_HOUSES, 2) * CITY_SIZE 
station_pos = np.array([CITY_SIZE/2, CITY_SIZE/2]) 

# --- CALCULUS KISMI: GRADIENT HESAPLAMA ---
def calc_gradient(s_pos, h_pos):
    """
    Maliyet Fonksiyonunun Türevi (Gradient).
    İstasyonun nereye gitmesi gerektiğini söyler.
    """
    grad = np.array([0.0, 0.0])
    for i in range(NUM_HOUSES):
        diff = s_pos - h_pos[i] # (x - xi), (y - yi)
        dist = np.linalg.norm(diff) + 1e-6 # 0'a bölünme hatası olmasın
        # Türev formülü
        grad += diff / dist
    return grad

fig, ax = plt.subplots(figsize=(10, 8))
ax.set_title("İNTERAKTİF OPTİMİZASYON\nEvleri (Mavi Kareleri) Mouse ile Sürükle!", fontsize=14, color='darkblue')
ax.set_xlim(0, CITY_SIZE)
ax.set_ylim(0, CITY_SIZE)

lines = [ax.plot([], [], 'g-', alpha=0.2)[0] for _ in range(NUM_HOUSES)] 
houses_plot, = ax.plot([], [], 'bs', markersize=12, label='Evler (Taşınabilir)') 
station_plot, = ax.plot([], [], 'ro', markersize=15, markeredgecolor='black', label='İstasyon (Calculus ile Otomatik)') 

ax.legend(loc='upper right')

dragging_idx = None 

def on_click(event):
    global dragging_idx
    if event.inaxes != ax: return
    
    click_pos = np.array([event.xdata, event.ydata])
    dists = np.linalg.norm(house_pos - click_pos, axis=1)
    nearest_idx = np.argmin(dists)
    
    if dists[nearest_idx] < 5: 
        dragging_idx = nearest_idx

def on_release(event):
    global dragging_idx
    dragging_idx = None 

def on_motion(event):
    if dragging_idx is not None and event.inaxes == ax:
        house_pos[dragging_idx] = [event.xdata, event.ydata]

fig.canvas.mpl_connect('button_press_event', on_click)
fig.canvas.mpl_connect('button_release_event', on_release)
fig.canvas.mpl_connect('motion_notify_event', on_motion)

def update(frame):
    global station_pos
    
    #Türevi hesapla ve istasyonu hareket ettir
    grad = calc_gradient(station_pos, house_pos)
    station_pos -= LEARNING_RATE * grad # Gradient Descent
    
    houses_plot.set_data(house_pos[:, 0], house_pos[:, 1])
    station_plot.set_data([station_pos[0]], [station_pos[1]])
    
    for i, line in enumerate(lines):
        line.set_data([house_pos[i, 0], station_pos[0]], [house_pos[i, 1], station_pos[1]])
        
    return houses_plot, station_plot, *lines

ani = FuncAnimation(fig, update, frames=200, interval=20, blit=True)

plt.show(block=True)