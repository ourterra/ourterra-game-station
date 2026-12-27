// A worn leather satchel left on a rock beside the trail: a close-up PBR material.
import * as THREE from 'three';

/** A flat outline with rounded lower corners, given depth and a soft bevel. */
function slab(width, top, bottom, radius, depth, bevel) {
  const half = width / 2;
  const shape = new THREE.Shape();
  shape.moveTo(-half, top);
  shape.lineTo(-half, bottom + radius);
  shape.quadraticCurveTo(-half, bottom, -half + radius, bottom);
  shape.lineTo(half - radius, bottom);
  shape.quadraticCurveTo(half, bottom, half, bottom + radius);
  shape.lineTo(half, top);
  shape.closePath();
  const geometry = new THREE.ExtrudeGeometry(shape, {
    depth, bevelEnabled: true, bevelThickness: bevel, bevelSize: bevel, bevelSegments: 3, curveSegments: 10,
  });
  geometry.translate(0, 0, -depth / 2);
  return geometry;
}

export function createSatchel(leather) {
  const hide = new THREE.MeshStandardMaterial({
    map: leather.albedo,
    normalMap: leather.normal,
    roughnessMap: leather.orm,
    aoMap: leather.orm,
    roughness: 0.75, // damp leather keeps a soft sheen
    metalness: 0,
  });
  for (const map of [leather.albedo, leather.normal, leather.orm]) map.repeat.set(2, 2);
  const worn = hide.clone();
  worn.color.setRGB(1.3, 1.15, 1.0);
  const dark = hide.clone();
  dark.color.setScalar(0.5);
  const brass = new THREE.MeshStandardMaterial({ color: 0xb08d4a, roughness: 0.3, metalness: 1 });

  const group = new THREE.Group();
  const add = (geometry, material, x, y, z) => {
    const mesh = new THREE.Mesh(geometry, material);
    mesh.position.set(x, y, z);
    mesh.castShadow = true;
    mesh.receiveShadow = true;
    group.add(mesh);
    return mesh;
  };
  add(slab(0.44, 0.29, 0, 0.09, 0.13, 0.016), hide, 0, 0, 0); // body
  add(slab(0.47, 0.31, 0.29, 0.008, 0.17, 0.008), worn, 0, 0, 0); // flap over the top
  add(slab(0.47, 0.305, 0.13, 0.1, 0.012, 0.008), worn, 0, 0, 0.09); // front flap
  for (const x of [-0.12, 0.12]) {
    add(new THREE.BoxGeometry(0.036, 0.15, 0.01), dark, x, 0.135, 0.108);
    add(new THREE.TorusGeometry(0.024, 0.006, 8, 20), brass, x, 0.1, 0.116);
    add(new THREE.BoxGeometry(0.006, 0.04, 0.006), brass, x, 0.1, 0.12);
  }
  // The shoulder strap falls behind the bag onto the rock.
  const strap = new THREE.CatmullRomCurve3([
    [-0.22, 0.27, 0], [-0.33, 0.2, -0.07], [-0.3, 0.02, -0.17], [-0.04, -0.03, -0.24],
    [0.26, 0.03, -0.18], [0.32, 0.2, -0.06], [0.22, 0.27, 0],
  ].map(([x, y, z]) => new THREE.Vector3(x, y, z)));
  add(new THREE.TubeGeometry(strap, 80, 0.013, 6), dark, 0, 0, 0);
  group.name = 'satchel';
  return group;
}
