import os
import sys

def main():
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', 'out')
    os.makedirs(out_dir, exist_ok=True)
    
    src_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'entry.png')
    dest_path = os.path.join(out_dir, 'entry.png')
    
    with open(src_path, 'rb') as f:
        data = f.read()
        
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        print('Error: Source file is not a valid PNG', file=sys.stderr)
        sys.exit(1)
        
    with open(dest_path, 'wb') as f:
        f.write(data)
        
    print(dest_path)
    print(len(data))

if __name__ == '__main__':
    main()
