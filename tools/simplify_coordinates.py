#!/usr/bin/env python3
"""
Simplify GeoJSON coordinates by removing points that are too close together.
This improves performance by reducing file size and rendering complexity.
"""

import json
import math
import sys
from pathlib import Path


def calculate_distance(coord1, coord2):
    """
    Calculate the Euclidean distance between two coordinates.
    For lat/lon, this is an approximation but sufficient for filtering nearby points.
    """
    lon_diff = coord1[0] - coord2[0]
    lat_diff = coord1[1] - coord2[1]
    return math.sqrt(lon_diff ** 2 + lat_diff ** 2)


def simplify_coordinates(coords, min_distance=0.001):
    """
    Remove coordinates that are too close to the previous coordinate.
    
    Args:
        coords: List of [lon, lat] coordinate pairs
        min_distance: Minimum distance between consecutive points (in degrees)
        
    Returns:
        Simplified list of coordinates
    """
    if len(coords) <= 2:
        return coords
    
    simplified = [coords[0]]  # Always keep the first point
    
    for i in range(1, len(coords) - 1):
        distance = calculate_distance(simplified[-1], coords[i])
        if distance >= min_distance:
            simplified.append(coords[i])
    
    # Always keep the last point
    simplified.append(coords[-1])
    
    return simplified


def simplify_geometry(geometry, min_distance=0.001):
    """
    Simplify geometry coordinates based on type.
    """
    if geometry['type'] == 'Polygon':
        # Polygon has an array of rings (outer ring + holes)
        geometry['coordinates'] = [
            simplify_coordinates(ring, min_distance)
            for ring in geometry['coordinates']
        ]
    elif geometry['type'] == 'MultiPolygon':
        # MultiPolygon has an array of polygons
        geometry['coordinates'] = [
            [simplify_coordinates(ring, min_distance) for ring in polygon]
            for polygon in geometry['coordinates']
        ]
    
    return geometry


def simplify_geojson(input_file, output_file, min_distance=0.001):
    """
    Load GeoJSON, simplify all geometries, and save to output file.
    
    Args:
        input_file: Path to input GeoJSON file
        output_file: Path to output GeoJSON file
        min_distance: Minimum distance between consecutive points (in degrees)
    """
    print(f"Loading {input_file}...")
    with open(input_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    original_count = 0
    simplified_count = 0
    
    print(f"Simplifying coordinates (min_distance={min_distance})...")
    
    for feature in data.get('features', []):
        if 'geometry' in feature:
            # Count original coordinates
            if feature['geometry']['type'] == 'Polygon':
                for ring in feature['geometry']['coordinates']:
                    original_count += len(ring)
            elif feature['geometry']['type'] == 'MultiPolygon':
                for polygon in feature['geometry']['coordinates']:
                    for ring in polygon:
                        original_count += len(ring)
            
            # Simplify
            feature['geometry'] = simplify_geometry(feature['geometry'], min_distance)
            
            # Count simplified coordinates
            if feature['geometry']['type'] == 'Polygon':
                for ring in feature['geometry']['coordinates']:
                    simplified_count += len(ring)
            elif feature['geometry']['type'] == 'MultiPolygon':
                for polygon in feature['geometry']['coordinates']:
                    for ring in polygon:
                        simplified_count += len(ring)
    
    reduction = ((original_count - simplified_count) / original_count * 100) if original_count > 0 else 0
    
    print(f"Original coordinates: {original_count:,}")
    print(f"Simplified coordinates: {simplified_count:,}")
    print(f"Reduction: {reduction:.1f}%")
    
    print(f"Saving to {output_file}...")
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, separators=(',', ':'))
    
    print("Done!")


if __name__ == '__main__':
    # Get the project root directory
    script_dir = Path(__file__).parent
    project_root = script_dir.parent
    
    input_file = project_root / 'data' / 'districts.json'
    output_file = project_root / 'data' / 'districts.json'
    
    # You can adjust this threshold:
    # 0.0001 degrees ≈ 11 meters at the equator (less in Germany)
    # 0.0002 degrees ≈ 22 meters
    # 0.0005 degrees ≈ 55 meters
    min_distance = 0.01
    
    if len(sys.argv) > 1:
        try:
            min_distance = float(sys.argv[1])
        except ValueError:
            print(f"Invalid min_distance value: {sys.argv[1]}")
            print("Usage: python simplify_coordinates.py [min_distance]")
            sys.exit(1)
    
    print(f"Starting coordinate simplification...")
    print(f"Input: {input_file}")
    print(f"Output: {output_file}")
    print(f"Minimum distance threshold: {min_distance} degrees")
    print()
    
    simplify_geojson(input_file, output_file, min_distance)
