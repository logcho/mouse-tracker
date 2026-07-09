import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
import os

def generate_static_image(input_file="mouse_data.csv", output_file="mouse_visualization.png"):
    if not os.path.exists(input_file):
        print(f"Error: {input_file} not found. Please run the tracker first.")
        return

    print(f"Loading data from {input_file}...")
    df = pd.read_csv(input_file)
    
    if df.empty:
        print("Error: No data in file.")
        return

    print(f"Found {len(df)} records. Generating visualization...")

    # We want the origin (0,0) to be top-left as in screen coordinates
    # matplotlib puts (0,0) at bottom-left by default, so we invert Y axis later
    x = df['x'].values
    y = df['y'].values

    # Create figure with 2 subplots: 1 for path, 1 for heatmap
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(20, 10))
    fig.suptitle("Mouse Movement Visualization", fontsize=20, color='white')
    fig.patch.set_facecolor('#1e1e2e')

    # Style axes
    for ax in (ax1, ax2):
        ax.set_facecolor('#1e1e2e')
        ax.tick_params(colors='white')
        ax.spines['bottom'].set_color('white')
        ax.spines['top'].set_color('white') 
        ax.spines['right'].set_color('white')
        ax.spines['left'].set_color('white')
        ax.invert_yaxis()

    # --- 1. Path Drawing ---
    ax1.set_title("Movement Path", color='white', fontsize=16)
    # Filter out massive jumps to avoid straight lines across screen
    diffs = np.sqrt(np.diff(x)**2 + np.diff(y)**2)
    
    # We can plot as a single line, but to handle jumps, it's better to plot segments or just plot everything 
    # and trust that jumps are rare (or just part of the tracking).
    # For a beautiful look, we use a thin cyan line with some alpha
    ax1.plot(x, y, color='#00ffff', alpha=0.5, linewidth=1)
    
    # Mark clicks if available
    clicks = df[df['event_type'].str.startswith('click_down')]
    if not clicks.empty:
        ax1.scatter(clicks['x'], clicks['y'], color='#ff00ff', s=50, label='Clicks', zorder=5)
        ax1.legend(facecolor='#1e1e2e', labelcolor='white')

    # --- 2. Heatmap ---
    ax2.set_title("Heatmap", color='white', fontsize=16)
    
    # Using hexbin for a nice heatmap look
    hb = ax2.hexbin(x, y, gridsize=100, cmap='inferno', mincnt=1, bins='log')
    cb = fig.colorbar(hb, ax=ax2, label='log10(count)')
    cb.ax.yaxis.set_tick_params(color='white')
    cb.outline.set_edgecolor('white')
    plt.setp(plt.getp(cb.ax.axes, 'yticklabels'), color='white')
    cb.set_label('log10(count)', color='white')

    plt.tight_layout()
    plt.savefig(output_file, dpi=300, facecolor=fig.get_facecolor(), edgecolor='none')
    print(f"Visualization saved to {output_file}")
    plt.close()

if __name__ == "__main__":
    generate_static_image()
