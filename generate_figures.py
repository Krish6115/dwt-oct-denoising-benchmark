import matplotlib.pyplot as plt
import matplotlib.patches as patches
import numpy as np
import os

def create_figure_4():
    """Generates Figure 4: Homomorphic Pipeline"""
    fig, ax = plt.subplots(figsize=(15, 3.5)) # Increased figsize for more space
    ax.axis('off')
    
    # Define blocks
    blocks = [
        "Input OCT Image\nI(x,y) = f(x,y) * n_s(x,y)",
        "Logarithmic\nTransformation\ng = ln(I + eps)",
        "Wavelet Transform\n& Shrinkage\nW_hat = shrink(W)",
        "Exponential\nTransformation\nI_hat = exp(g_hat)-eps",
        "Denoised Restored\nOCT Image"
    ]
    
    x_centers = np.linspace(0.1, 0.9, len(blocks))
    y_center = 0.5
    box_w = 0.14 # Reduced box width to increase space between blocks
    box_h = 0.35
    
    for i, (text, x) in enumerate(zip(blocks, x_centers)):
        # Draw box
        rect = patches.FancyBboxPatch((x - box_w/2, y_center - box_h/2), box_w, box_h, 
                                      boxstyle="round,pad=0.03", ec="black", fc="lightblue", lw=1.5)
        ax.add_patch(rect)
        # Add text
        ax.text(x, y_center, text, ha='center', va='center', fontsize=9.5, wrap=True)
        
        # Draw arrows
        if i < len(blocks) - 1:
            next_x = x_centers[i+1]
            # Ensure arrow starts right after the box and ends right before the next box
            ax.annotate("", xy=(next_x - box_w/2 - 0.01, y_center), xytext=(x + box_w/2 + 0.01, y_center),
                        arrowprops=dict(arrowstyle="->", lw=2, color='black'))
            
    plt.tight_layout()
    os.makedirs('figures', exist_ok=True)
    plt.savefig('figures/figure_4_homomorphic_pipeline.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated figures/figure_4_homomorphic_pipeline.png")

def create_figure_5():
    """Generates Figure 5: DWT 3-Level Decomposition"""
    fig, ax = plt.subplots(figsize=(6, 6))
    ax.axis('off')
    
    # Colors
    c_ll = "#D4EDDA" # Light green
    c_lh = "#FFF3CD" # Light yellow
    c_hl = "#E2D9F3" # Light purple
    c_hh = "#F8D7DA" # Light red
    
    def draw_box(x, y, w, h, text, color, highlight=False):
        lw = 2.5 if highlight else 1.0
        ec = "red" if highlight else "black"
        rect = patches.Rectangle((x, y), w, h, ec=ec, fc=color, lw=lw)
        ax.add_patch(rect)
        ax.text(x + w/2, y + h/2, text, ha='center', va='center', fontsize=12, fontweight='bold')

    # Level 1
    draw_box(0.5, 0.5, 0.5, 0.5, "HL_1", c_hl)
    draw_box(0, 0, 0.5, 0.5, "LH_1", c_lh)
    draw_box(0.5, 0, 0.5, 0.5, "HH_1\n(Noise Estimate)", c_hh, highlight=True)
    
    # Level 2
    draw_box(0.25, 0.75, 0.25, 0.25, "HL_2", c_hl)
    draw_box(0, 0.5, 0.25, 0.25, "LH_2", c_lh)
    draw_box(0.25, 0.5, 0.25, 0.25, "HH_2", c_hh)
    
    # Level 3
    draw_box(0, 0.875, 0.125, 0.125, "LL_3", c_ll)
    draw_box(0.125, 0.875, 0.125, 0.125, "HL_3", c_hl)
    draw_box(0, 0.75, 0.125, 0.125, "LH_3", c_lh)
    draw_box(0.125, 0.75, 0.125, 0.125, "HH_3", c_hh)
    
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    
    os.makedirs('figures', exist_ok=True)
    plt.savefig('figures/figure_5_dwt_decomposition.png', dpi=300, bbox_inches='tight')
    plt.close()
    print("Generated figures/figure_5_dwt_decomposition.png")

def create_figure_7_mock():
    """Generates Figure 7 using a mock noisy image if original is missing"""
    try:
        from PIL import Image
        fig, ax = plt.subplots(figsize=(8, 6))
        
        # Try to load the real image, if not create a mock one
        img_path = 'Sparsity_SDOCT_DATASET_2012/1/1_Averaged Image.tif'
        if os.path.exists(img_path):
            img = np.array(Image.open(img_path))
            ax.imshow(img, cmap='gray')
            h, w = img.shape[:2]
        else:
            # Mock OCT-like gradient
            y, x = np.mgrid[0:500, 0:1000]
            img = np.exp(-((y-300)**2)/(2*50**2)) * 255
            img += np.random.normal(0, 20, img.shape)
            ax.imshow(img, cmap='gray')
            h, w = 500, 1000
        
        # Draw ROI 1 (Retinal Signal) - middle/bottom area
        roi_s = patches.Rectangle((w*0.4, h*0.55), w*0.2, h*0.15, ec='#00FF00', fc='none', lw=2.5)
        ax.add_patch(roi_s)
        ax.text(w*0.4, h*0.53, "ROI_s (Retinal Signal Layer)", color='#00FF00', fontsize=11, fontweight='bold')
        
        # Draw ROI 2 (Background Noise) - top area
        roi_b = patches.Rectangle((w*0.4, h*0.1), w*0.2, h*0.15, ec='#FFCC00', fc='none', lw=2.5)
        ax.add_patch(roi_b)
        ax.text(w*0.4, h*0.08, "ROI_b (Vitreous Background)", color='#FFCC00', fontsize=11, fontweight='bold')
        
        # Add legend with raw strings for LaTeX
        textstr = r'$\mathit{CNR} = \dfrac{|\mu_s - \mu_b|}{\sqrt{\sigma_s^2 + \sigma_b^2}}$' + '\n\n' + r'$\mathit{ENL} = \dfrac{\mu_b^2}{\sigma_b^2}$'
        props = dict(boxstyle='round,pad=0.5', facecolor='black', alpha=0.75, edgecolor='white')
        ax.text(0.05, 0.95, textstr, transform=ax.transAxes, fontsize=12, color='white',
                verticalalignment='top', bbox=props)
                
        ax.axis('off')
        os.makedirs('figures', exist_ok=True)
        plt.savefig('figures/figure_7_cnr_roi.png', dpi=300, bbox_inches='tight')
        plt.close()
        print("Generated figures/figure_7_cnr_roi.png")
    except Exception as e:
        print(f"Failed to generate Figure 7: {e}")

if __name__ == "__main__":
    print("Generating figures...")
    create_figure_4()
    create_figure_5()
    create_figure_7_mock()
    print("Done. Check the 'figures' directory.")
