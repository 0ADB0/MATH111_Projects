import matplotlib
try:
    matplotlib.use('TkAgg')
except:
    pass

import numpy as np
import matplotlib.pyplot as plt
from matplotlib.widgets import Slider, Button

# --- PROBLEM SABİTLERİ ---
NEHIR_GENISLIGI = 50   # metre (w)
NEHIR_UZUNLUGU = 120   # metre (d)
KARA_MALIYETI = 8      # $/metre (C_L)
SU_MALIYETI = 20       # $/metre (C_W)

# --- CALCULUS FONKSİYONLARI ---
def maliyet_fonksiyonu(x):
    """
    C(x) = (Kara_Maliyeti * (d - x)) + (Su_Maliyeti * sqrt(x^2 + w^2))
    Burada x: Kablonun sudan çıktığı noktanın B noktasına yatay uzaklığı değil,
    sudan geçişteki yatay mesafedir.
    """
    # Kara yolu: (Toplam uzunluk - x)
    kara_yolu = NEHIR_UZUNLUGU - x
    # Su yolu: Hipotenüs
    su_yolu = np.sqrt(x**2 + NEHIR_GENISLIGI**2)
    
    return (KARA_MALIYETI * kara_yolu) + (SU_MALIYETI * su_yolu)

def turev_hesapla():
    """
    C'(x) = 0 yapan x değerini (Kritik Nokta) bulur.
    Teorik Formül: x = w * C_L / sqrt(C_W^2 - C_L^2)
    """
    try:
        if SU_MALIYETI <= KARA_MALIYETI:
            return NEHIR_UZUNLUGU # Su ucuzsa direkt sudan git
        
        pay = NEHIR_GENISLIGI * KARA_MALIYETI
        payda = np.sqrt(SU_MALIYETI**2 - KARA_MALIYETI**2)
        optimal_x = pay / payda
        
        # Sınır kontrolü (0 ile d arasında olmalı)
        if optimal_x > NEHIR_UZUNLUGU: return NEHIR_UZUNLUGU
        return optimal_x
    except:
        return 0


fig, (ax_map, ax_graph) = plt.subplots(1, 2, figsize=(15, 7))
plt.subplots_adjust(bottom=0.25, wspace=0.3)

fig.suptitle(f"Calculus Optimizasyon Projesi: Kablo Döşeme Maliyeti\nKara Maliyeti: ${KARA_MALIYETI}/m | Su Maliyeti: ${SU_MALIYETI}/m", 
             fontsize=14, fontweight='bold', color='darkblue')

def haritayi_ciz(x_val):
    ax_map.clear()
    
    ax_map.fill_between([-10, NEHIR_UZUNLUGU+10], 0, NEHIR_GENISLIGI, color='#00BFFF', alpha=0.4, label='NEHİR (Pahalı)')
    ax_map.fill_between([-10, NEHIR_UZUNLUGU+10], -20, 0, color='#32CD32', alpha=0.4, label='KARA (Ucuz)')
    
    
    start_point = (0, 0) # A
    enter_water_point = (NEHIR_UZUNLUGU - x_val, 0) 
    end_point = (NEHIR_UZUNLUGU, NEHIR_GENISLIGI) 
    
    ax_map.plot([start_point[0], enter_water_point[0]], [0, 0], 'k-', linewidth=4, label='Kara Hattı')
    ax_map.plot([enter_water_point[0], end_point[0]], [0, end_point[1]], 'r--', linewidth=4, label='Su Hattı')
    
    ax_map.plot(*start_point, 'ks', markersize=10, label='A (Santral)')
    ax_map.plot(*end_point, 'rs', markersize=10, label='B (Ada/Hedef)')
    ax_map.plot(*enter_water_point, 'yo', markersize=12, markeredgecolor='black', label='P (Geçiş Noktası)')
    
    ax_map.text(start_point[0], -10, "A", fontsize=12, fontweight='bold')
    ax_map.text(end_point[0]+2, end_point[1], "B", fontsize=12, fontweight='bold')
    ax_map.text(enter_water_point[0], -12, f"x={x_val:.1f}m", fontsize=10, color='red', fontweight='bold')

    ax_map.set_title("Fiziksel Harita")
    ax_map.set_xlabel("Mesafe (metre)")
    ax_map.set_yticks([])
    ax_map.legend(loc='upper left')
    ax_map.grid(True, linestyle=':', alpha=0.6)

# 2. GRAFİK: MALİYET FONKSİYONU C(x)
x_range = np.linspace(0, NEHIR_UZUNLUGU, 500)
y_costs = [maliyet_fonksiyonu(x) for x in x_range]

def grafik_guncelle(current_x):
    ax_graph.clear()
    
    # Ana Fonksiyon Eğrisi
    ax_graph.plot(x_range, y_costs, 'b-', linewidth=2, label='Maliyet Fonksiyonu C(x)')
    
    # Şu anki konum
    current_cost = maliyet_fonksiyonu(current_x)
    ax_graph.plot(current_x, current_cost, 'ro', markersize=10, zorder=5)
    
    # Teğet Çizgisi (Türevi göstermek için) - Opsiyonel ama havalı
    # Min noktada teğet yatay olur
    
    ax_graph.annotate(f'Şu Anki Maliyet:\n${current_cost:.2f}', 
                      xy=(current_x, current_cost), 
                      xytext=(current_x + 10, current_cost + 200),
                      arrowprops=dict(facecolor='black', shrink=0.05),
                      bbox=dict(boxstyle="round,pad=0.3", fc="yellow", ec="black", alpha=0.8))

    ax_graph.set_title("Maliyet Fonksiyonu Grafiği")
    ax_graph.set_xlabel("Sudaki Yatay Mesafe (x)")
    ax_graph.set_ylabel("Toplam Maliyet ($)")
    ax_graph.grid(True)
    ax_graph.legend()

initial_x = 0
haritayi_ciz(initial_x)
grafik_guncelle(initial_x)

ax_slider = plt.axes([0.20, 0.1, 0.60, 0.03], facecolor='lightgoldenrodyellow')
slider = Slider(ax_slider, 'Su Geçiş Mesafesi (x)', 0, NEHIR_UZUNLUGU, valinit=initial_x, color='blue')

def update(val):
    haritayi_ciz(slider.val)
    grafik_guncelle(slider.val)
    fig.canvas.draw_idle()

slider.on_changed(update)

ax_button = plt.axes([0.4, 0.025, 0.2, 0.05])
button = Button(ax_button, 'CALCULUS İLE OPTİMİZE ET', color='lime', hovercolor='green')

def solve_calculus(event):
    opt_x = turev_hesapla()
    slider.set_val(opt_x)
    
    min_cost = maliyet_fonksiyonu(opt_x)
    ax_graph.axvline(opt_x, color='green', linestyle='--', alpha=0.7, label='Türev = 0 Noktası')
    ax_graph.text(opt_x, min_cost - 100, "Global Minimum", color='green', fontweight='bold', ha='center')
    ax_graph.legend()
    fig.canvas.draw_idle()

button.on_clicked(solve_calculus)

plt.show(block=True)