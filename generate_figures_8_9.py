import matplotlib.pyplot as plt
import matplotlib.patches as patches
import os

def draw_box(ax, center_x, center_y, width, height, text, fc="white", ec="black", lw=1.5, fontsize=10, fontweight='normal'):
    rect = patches.FancyBboxPatch((center_x - width/2, center_y - height/2), width, height, 
                                  boxstyle="round,pad=0.02", ec=ec, fc=fc, lw=lw)
    ax.add_patch(rect)
    ax.text(center_x, center_y, text, ha='center', va='center', fontsize=fontsize, fontweight=fontweight, wrap=True)

def draw_arrow(ax, x1, y1, x2, y2):
    ax.annotate("", xy=(x2, y2), xytext=(x1, y1),
                arrowprops=dict(arrowstyle="->", lw=2, color='black'))

def create_figure_8():
    """Generates Figure 8: Track A vs Track B"""
    fig, ax = plt.subplots(figsize=(14, 10))
    ax.axis('off')
    
    # Title
    draw_box(ax, 0.5, 0.9, 0.6, 0.08, "DUKE SDOCT 2012 BENCHMARK DATASET", fc="#D4EDDA", ec="#28a745", lw=2, fontsize=12, fontweight='bold')
    
    # Track Headers
    draw_box(ax, 0.25, 0.75, 0.4, 0.06, "TRACK A: REAL CLINICAL OCT", fc="#E2D9F3", fontsize=11, fontweight='bold')
    draw_box(ax, 0.75, 0.75, 0.4, 0.06, "TRACK B: SYNTHETIC NOISE BENCHMARK", fc="#FFF3CD", fontsize=11, fontweight='bold')
    
    # Track A Pipeline
    a_nodes = [
        (0.60, "Input: 17 Raw Single-Frame B-Scans\n(Naturally corrupted by physical speckle)"),
        (0.45, "Reference: Registered Multi-Frame\nAveraged B-Scan"),
        (0.30, "Pipeline:\n- Standard 2D DWT\n- Homomorphic Log-DWT"),
        (0.15, "Parameter Space (144 configs/dataset):\n6 Wavelets x 4 Levels x 2 Modes x 3 Rules"),
        (0.00, "Primary Objectives:\n- Assess real in-vivo speckle reduction\n- Contrast & structural preservation\n- Clinical metric validation (CNR, ENL)")
    ]
    
    # Track B Pipeline
    b_nodes = [
        (0.60, "Input: 17 Averaged High-SNR\nReference B-Scans"),
        (0.45, "Synthetic Noise Injections (Controlled):\n- Gaussian (sigma in [0.01, 0.10])\n- Speckle Mult (var in [0.01, 0.10])\n- Poisson Shot (peak in [1.0, 1000.0])\n- Salt & Pepper (amt in [0.01, 0.10])"),
        (0.30, "Parameter Space (2,304 configs/dataset):\n16 Noise Conditions x 144 Wavelet Configs"),
        (0.15, "Primary Objectives:\n- Controlled noise robustness evaluation\n- Ground-truth convergence analysis\n- Sensitivity to known noise distributions")
    ]
    
    # Draw Track A nodes
    for i, (y, text) in enumerate(a_nodes):
        draw_box(ax, 0.25, y, 0.42, 0.10, text)
        if i == 0:
            draw_arrow(ax, 0.25, 0.72, 0.25, y + 0.05)
        else:
            prev_y = a_nodes[i-1][0]
            draw_arrow(ax, 0.25, prev_y - 0.05, 0.25, y + 0.05)
            
    # Draw Track B nodes
    for i, (y, text) in enumerate(b_nodes):
        draw_box(ax, 0.75, y, 0.42, 0.11, text)
        if i == 0:
            draw_arrow(ax, 0.75, 0.72, 0.75, y + 0.055)
        else:
            prev_y = b_nodes[i-1][0]
            draw_arrow(ax, 0.75, prev_y - 0.055, 0.75, y + 0.055)
            
    # Top bifurcation arrows
    draw_arrow(ax, 0.5, 0.86, 0.25, 0.78)
    draw_arrow(ax, 0.5, 0.86, 0.75, 0.78)
    
    ax.set_xlim(0, 1)
    ax.set_ylim(-0.1, 1)
    
    os.makedirs('figures', exist_ok=True)
    plt.savefig('figures/figure_8_track_a_track_b.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated figures/figure_8_track_a_track_b.png")

def create_figure_9():
    """Generates Figure 9: Dataset Organization and Experimental Workflow Mapping"""
    fig, ax = plt.subplots(figsize=(12, 8))
    ax.axis('off')
    
    # Hierarchy
    draw_box(ax, 0.5, 0.9, 0.6, 0.08, "Duke University SDOCT Dataset (2012)", fc="#D4EDDA", fontsize=12, fontweight='bold')
    draw_arrow(ax, 0.5, 0.86, 0.5, 0.79)
    
    draw_box(ax, 0.5, 0.75, 0.6, 0.08, "17 Subject Datasets (Patients / Eyes)\nSpectralis SDOCT, ~970 x 520 px per B-scan, 8-bit depth", fc="#E2D9F3")
    
    # Data Structure per ID
    draw_arrow(ax, 0.5, 0.71, 0.2, 0.59)
    draw_arrow(ax, 0.5, 0.71, 0.5, 0.59)
    draw_arrow(ax, 0.5, 0.71, 0.8, 0.59)
    
    draw_box(ax, 0.2, 0.55, 0.24, 0.08, "[ID]_Raw Image.tif\n(1 Single-frame acquisition)")
    draw_box(ax, 0.5, 0.55, 0.24, 0.08, "[ID]_Averaged Image.tif\n(Hardware/software avg)")
    draw_box(ax, 0.8, 0.55, 0.24, 0.08, "S_MSBTD result.tif\n(Duke dictionary result)")
    
    # Tracks - spread them out to x=0.25 and x=0.75 to prevent overlap
    draw_arrow(ax, 0.2, 0.51, 0.25, 0.39)
    draw_arrow(ax, 0.5, 0.51, 0.75, 0.39)
    
    draw_box(ax, 0.25, 0.35, 0.4, 0.08, "Datasets 1-17 -> Track A Execution\n4,964 total runs (including baselines)", fc="#FFF3CD")
    draw_box(ax, 0.75, 0.35, 0.4, 0.08, "Datasets 1-17 -> Track B Execution\n40,256 total runs", fc="#FFF3CD")
    
    # Total
    draw_arrow(ax, 0.25, 0.31, 0.45, 0.19)
    draw_arrow(ax, 0.75, 0.31, 0.55, 0.19)
    
    draw_box(ax, 0.5, 0.15, 0.5, 0.08, "Total Empirical Sweep:\n45,220 total validated experiment evaluations", fc="#F8D7DA", lw=2, fontsize=12, fontweight='bold')
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0.05, 1)
    
    os.makedirs('figures', exist_ok=True)
    plt.savefig('figures/figure_9_dataset_experimental_tracks.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated figures/figure_9_dataset_experimental_tracks.png")

if __name__ == "__main__":
    print("Generating figures 8 and 9...")
    create_figure_8()
    create_figure_9()
    print("Done.")
