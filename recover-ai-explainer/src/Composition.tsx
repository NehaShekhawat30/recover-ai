import { Composition, Series, Audio, staticFile } from "remotion";
import { Scene2_Intro } from "./scenes/Scene2_Intro";
import { Scene6_Guardrails } from "./scenes/Scene6_Guardrails";

export const MyComposition = () => {
  return (
    <>
      {/* Individual Scene Proof of Concepts */}
      <Composition
        id="Scene2-ProofOfConcept"
        component={Scene2_Intro}
        durationInFrames={750} // 25 seconds @ 30fps
        fps={30}
        width={1920}
        height={1080}
      />
      <Composition
        id="Scene6-ProofOfConcept"
        component={Scene6_Guardrails}
        durationInFrames={1350} // 45 seconds @ 30fps
        fps={30}
        width={1920}
        height={1080}
      />
      
      {/* Full Video Compilation */}
      <Composition
        id="RecoverAI-Explainer-Full"
        component={FullVideo}
        durationInFrames={9000} // Total 300s @ 30fps
        fps={30}
        width={1920}
        height={1080}
      />
    </>
  );
};

export const FullVideo: React.FC = () => {
  return (
    <>
      {/* 
        Voiceover and Background Music tracks
        Uncomment when audio files are added to the 'public' folder 
      */}
      {/* <Audio src={staticFile("voiceover.mp3")} volume={1} /> */}
      {/* <Audio src={staticFile("background-music.mp3")} volume={0.1} /> */}

      <Series>
        {/* Placeholder for Scene 1 */}
        <Series.Sequence durationInFrames={750}>
          <div style={{ flex: 1, backgroundColor: 'black' }} />
        </Series.Sequence>
        
        <Series.Sequence durationInFrames={750}>
          <Scene2_Intro />
        </Series.Sequence>

        {/* Placeholder for Scenes 3, 4, 5 */}
        <Series.Sequence durationInFrames={3150}>
          <div style={{ flex: 1, backgroundColor: 'black' }} />
        </Series.Sequence>

        <Series.Sequence durationInFrames={1350}>
          <Scene6_Guardrails />
        </Series.Sequence>

        {/* Placeholder for remaining scenes */}
        <Series.Sequence durationInFrames={3000}>
          <div style={{ flex: 1, backgroundColor: 'black' }} />
        </Series.Sequence>
      </Series>
    </>
  );
};
