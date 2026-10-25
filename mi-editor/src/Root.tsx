import { Composition } from "remotion";
import { datos } from "./datos";
import { Reel } from "./Reel";

export const RemotionRoot: React.FC = () => {
  return (
    <Composition
      id="Reel"
      component={Reel}
      durationInFrames={Math.max(1, datos.durationInFrames)}
      fps={datos.fps}
      width={1080}
      height={1920}
    />
  );
};
