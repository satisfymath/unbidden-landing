// face_check.swift — cuenta caras (Apple Vision) en cada imagen. Uso: swift face_check.swift a.png b.png … → "a.png 0" por línea
import Foundation; import Vision; import CoreImage
for p in CommandLine.arguments.dropFirst() {
  guard let ci = CIImage(contentsOf: URL(fileURLWithPath: p)) else { print(p, -1); continue }
  let req = VNDetectFaceRectanglesRequest(); let h = VNImageRequestHandler(ciImage: ci)
  try? h.perform([req]); let n = (req.results ?? []).filter { $0.confidence > 0.6 }.count
  print(p, n)
}
