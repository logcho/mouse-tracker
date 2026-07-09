import argparse
import time

def main():
    parser = argparse.ArgumentParser(description="System-wide Mouse Tracker and Visualizer")
    parser.add_argument('--mode', type=str, choices=['headless', 'live', 'static'], default='live',
                        help="Mode to run: 'headless' (track only), 'live' (track + live visualize), 'static' (generate image from saved data)")
    parser.add_argument('--output', type=str, default='mouse_data.csv',
                        help="Data file to save to or read from (default: mouse_data.csv)")
    parser.add_argument('--image', type=str, default='mouse_visualization.png',
                        help="Output image file name for static mode (default: mouse_visualization.png)")
    
    args = parser.parse_args()

    if args.mode == 'headless':
        from tracker import MouseTracker
        print(f"Starting headless tracking. Saving to {args.output}.")
        print("Press Ctrl+C to stop tracking.")
        tracker = MouseTracker(args.output)
        tracker.start()
        try:
            while True:
                time.sleep(2)
                tracker.flush_data()
        except KeyboardInterrupt:
            print("\nStopping tracker...")
            tracker.stop()
            print("Data saved.")
            
    elif args.mode == 'live':
        from live_view import start_live_view
        start_live_view(output_file=args.output)
        
    elif args.mode == 'static':
        from static_view import generate_static_image
        generate_static_image(input_file=args.output, output_file=args.image)

if __name__ == "__main__":
    main()
