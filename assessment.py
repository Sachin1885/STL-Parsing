
import struct
import math

def parse_stl_binary(file_path):
    """
    Parses a binary STL file and yields each triangle's vertices.
    """
    with open(file_path, 'rb') as f:
        # Skip header (80 bytes)
        f.seek(80)
        # Read number of triangles (4 bytes, uint32)
        n_triangles_data = f.read(4)
        if not n_triangles_data:
            return
        n_triangles = struct.unpack('<I', n_triangles_data)[0]
        
        for _ in range(n_triangles):
            # Each triangle is 50 bytes:
            # 12 bytes: normal (3 floats)
            # 12 bytes: v1 (3 floats)
            # 12 bytes: v2 (3 floats)
            # 12 bytes: v3 (3 floats)
            # 2 bytes: attribute byte count
            data = f.read(50)
            if len(data) < 50:
                break
            
            # We only need the vertices for volume and bounding box
            # v1: data[12:24], v2: data[24:36], v3: data[36:48]
            v1 = struct.unpack('<fff', data[12:24])
            v2 = struct.unpack('<fff', data[24:36])
            v3 = struct.unpack('<fff', data[36:48])
            yield v1, v2, v3

def compute_volume_and_bbox(stl_path):
    """
    Computes volume using signed tetrahedra method and finds the axis-aligned bounding box.
    """
    total_volume = 0.0
    min_x = min_y = min_z = float('inf')
    max_x = max_y = max_z = float('-inf')
    
    for v1, v2, v3 in parse_stl_binary(stl_path):
        # Bounding Box
        for v in [v1, v2, v3]:
            min_x = min(min_x, v[0])
            min_y = min(min_y, v[1])
            min_z = min(min_z, v[2])
            max_x = max(max_x, v[0])
            max_y = max(max_y, v[1])
            max_z = max(max_z, v[2])
            
        # Signed Tetrahedron Volume: (v1 . (v2 x v3)) / 6
        # Using cross product of v2 and v3
        cp_x = v2[1] * v3[2] - v2[2] * v3[1]
        cp_y = v2[2] * v3[0] - v2[0] * v3[2]
        cp_z = v2[0] * v3[1] - v2[1] * v3[0]
        
        # Dot product with v1
        signed_vol = (v1[0] * cp_x + v1[1] * cp_y + v1[2] * cp_z) / 6.0
        total_volume += signed_vol
        
    return abs(total_volume), (min_x, max_x, min_y, max_y, min_z, max_z)

def compute_perimeter_at_z(triangles, z):
    """
    Computes the total perimeter of the cross-section at height z.
    """
    perimeter = 0.0
    for v1, v2, v3 in triangles:
        z_coords = [v1[2], v2[2], v3[2]]
        min_z_tri = min(z_coords)
        max_z_tri = max(z_coords)
        
        # Triangle must strictly span across z to form a line segment intersection.
        # If z matches a vertex exactly, it's a point (0 length).
        # If z matches an edge, it will be handled by the two adjacent triangles.
        if min_z_tri <= z <= max_z_tri:
            if max_z_tri == min_z_tri:
                continue # Horizontal triangle
                
            # Find intersection points with the 3 edges
            points = []
            vertices = [v1, v2, v3]
            for i in range(3):
                p1, p2 = vertices[i], vertices[(i + 1) % 3]
                if (p1[2] <= z < p2[2]) or (p2[2] <= z < p1[2]):
                    # Edge intersects z
                    t = (z - p1[2]) / (p2[2] - p1[2])
                    ix = p1[0] + t * (p2[0] - p1[0])
                    iy = p1[1] + t * (p2[1] - p1[1])
                    points.append((ix, iy))
            
            if len(points) == 2:
                p_a, p_b = points[0], points[1]
                perimeter += math.sqrt((p_a[0] - p_b[0])**2 + (p_a[1] - p_b[1])**2)
    return perimeter

def estimate_print_time(stl_path, bbox, layer_height=0.2, speed=60.0):
    """
    Estimates print time by slicing the model and summing perimeters.
    """
    min_z, max_z = bbox[4], bbox[5]
    triangles = list(parse_stl_binary(stl_path))
    
    total_perimeter = 0.0
    # Start at min_z + half layer height for better sampling
    z = min_z + (layer_height / 2.0)
    
    # Group triangles by Z ranges for optimization
    tri_z_ranges = []
    for tri in triangles:
        z_vals = [tri[0][2], tri[1][2], tri[2][2]]
        tri_z_ranges.append((min(z_vals), max(z_vals), tri))
    
    layer_idx = 0
    while z <= max_z:
        # Filter triangles that intersect this Z
        active_triangles = [tri for z_min, z_max, tri in tri_z_ranges if z_min <= z <= z_max]
        layer_perimeter = compute_perimeter_at_z(active_triangles, z)
        total_perimeter += layer_perimeter
        z += layer_height
        layer_idx += 1
        if layer_idx % 100 == 0:
            print(f"  Processed {layer_idx} layers...")
            
    print_time_seconds = total_perimeter / speed
    return print_time_seconds, total_perimeter

if __name__ == "__main__":
    stl_file = "DrucksShoe.stl"
    
    print(f"Analyzing {stl_file}...")
    volume, bbox = compute_volume_and_bbox(stl_file)
    
    min_x, max_x, min_y, max_y, min_z, max_z = bbox
    height = max_z - min_z
    layer_height = 0.2
    layer_count = int(height / layer_height)
    
    print("-" * 30)
    print("Task 1: Volume Computation")
    print(f"Volume: {volume:.2f} mm³")
    print("-" * 30)
    print("Task 2: Bounding Box and Layer Count")
    print(f"Bounding Box X: [{min_x:.2f}, {max_x:.2f}]")
    print(f"Bounding Box Y: [{min_y:.2f}, {max_y:.2f}]")
    print(f"Bounding Box Z: [{min_z:.2f}, {max_z:.2f}]")
    print(f"Model Height: {height:.2f} mm")
    print(f"Layer Count (at {layer_height} mm): {layer_count}")
    print("-" * 30)
    
    print("Task 3: Print Time Estimation (this may take a minute)...")
    speed = 60.0 # mm/s
    print_time_sec, total_perim = estimate_print_time(stl_file, bbox, layer_height, speed)
    print(f"Total Perimeter Length: {total_perim:.2f} mm")
    print(f"Estimated Print Time: {print_time_sec:.2f} seconds")
    print(f"Estimated Print Time: {print_time_sec / 60.0:.2f} minutes")
    print("-" * 30)
