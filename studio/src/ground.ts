import * as T from "three";

// Render the underside of the model. Surfaces higher off the ground contribute
// less occlusion. A separable blur makes the contact shadow soft even on small
// previews. Rebuild only when geometry moves, never on an orbit or zoom.
export function contactShadow(renderer: T.WebGLRenderer, scene: T.Scene) {
  const target = () => new T.WebGLRenderTarget(256, 256);
  const depth = target(),
    blur = target();
  const camera = new T.OrthographicCamera(-2, 2, 2, -2, 0, 4);
  camera.up.set(0, 0, 1);
  const occlusion = new T.ShaderMaterial({
    side: T.DoubleSide,
    vertexShader:
      "void main(){gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.0);}",
    fragmentShader:
      "void main(){gl_FragColor=vec4(1.0,1.0,1.0,0.68*exp(-28.0*gl_FragCoord.z)+0.32*exp(-5.0*gl_FragCoord.z));}",
  });
  const uniforms = {
    inputMap: { value: depth.texture },
    stepUV: { value: new T.Vector2() },
  };
  const pass = new T.ShaderMaterial({
    uniforms,
    vertexShader:
      "varying vec2 tex; void main(){tex=uv; gl_Position=vec4(position,1.0);}",
    fragmentShader: `
      uniform sampler2D inputMap;
      uniform vec2 stepUV;
      varying vec2 tex;
      void main() {
        float v=0.0;
        float total=0.0;
        for (int i=-7;i<=7;i++){
          float f=float(i);
          float w=exp(-f*f/4.0)+0.24*exp(-f*f/26.0);
          total+=w;
          v+=w*texture2D(inputMap,tex+stepUV*f).a;
        }
        gl_FragColor=vec4(1.0,1.0,1.0,v/total);
      }
    `,
  });
  const quad = new T.Mesh(new T.PlaneGeometry(2, 2), pass);
  quad.frustumCulled = false;
  const plane = new T.Mesh(
    new T.PlaneGeometry(4, 4),
    new T.MeshBasicMaterial({
      color: 0x243046,
      map: depth.texture,
      transparent: true,
      depthWrite: false,
      opacity: 0.58,
      toneMapped: false,
      side: T.BackSide,
    }),
  );
  plane.rotation.x = Math.PI / 2;
  scene.add(plane);
  function update(base: number, bounds?: T.Box3) {
    // Restrict alpha blending to the projected footprint and the seven-pixel
    // blur margin. Posed assemblies may extend beyond the normalized box.
    const half = (min = -1, max = 1) =>
      Math.min(2, Math.max(0, -min, max) + 8 * (4 / 256));
    const x = half(bounds?.min.x, bounds?.max.x) / 2;
    const z = half(bounds?.min.z, bounds?.max.z) / 2;
    plane.scale.set(x, z, 1);
    depth.texture.repeat.set(x, z);
    depth.texture.offset.set((1 - x) / 2, (1 - z) / 2);
    plane.position.y = base - 0.001;
    camera.position.set(0, base - 0.004, 0);
    camera.lookAt(0, base + 1, 0);
    const shadows = renderer.shadowMap.enabled;
    const previous = renderer.getRenderTarget();
    plane.visible = false;
    // An all-glass model transmits light through its footprint. Keeping
    // the full shadow under the center would make its base appear opaque.
    let opaque = false;
    scene.traverseVisible((node) => {
      if (opaque || !(node instanceof T.Mesh)) return;
      const materials = Array.isArray(node.material)
        ? node.material
        : [node.material];
      opaque = materials.some((material) => !material.transparent);
    });
    plane.material.opacity = opaque ? 0.58 : 0.19;
    renderer.shadowMap.enabled = false;
    scene.overrideMaterial = occlusion;
    renderer.setRenderTarget(depth);
    renderer.render(scene, camera);
    scene.overrideMaterial = null;
    renderer.shadowMap.enabled = shadows;
    uniforms.inputMap.value = depth.texture;
    uniforms.stepUV.value.set(1 / 256, 0);
    renderer.setRenderTarget(blur);
    renderer.render(quad, camera);
    uniforms.inputMap.value = blur.texture;
    uniforms.stepUV.value.set(0, 1 / 256);
    renderer.setRenderTarget(depth);
    renderer.render(quad, camera);
    renderer.setRenderTarget(previous);
    plane.visible = true;
  }
  return {
    plane,
    update,
    dispose() {
      plane.removeFromParent();
      plane.geometry.dispose();
      plane.material.dispose();
      depth.dispose();
      blur.dispose();
      quad.geometry.dispose();
      pass.dispose();
      occlusion.dispose();
    },
  };
}
