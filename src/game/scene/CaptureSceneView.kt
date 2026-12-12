package game.scene

import game.model.*
import korlibs.audio.sound.*
import korlibs.korge.view.*
import korlibs.math.geom.*
import korlibs.time.*

/**
 * Draws the end of level 9 ([CaptureScene]): the guards who walk in on the figure, their torches and
 * their footsteps. The figure himself is drawn by the scene's own echo code, and the dead beams and
 * bots by theirs. Out of GameplayScene because `sceneMain` sits close to the JVM's 64KB method limit.
 *
 * The guards are built here the way GameplayScene builds the level's own (same frames, same scale,
 * same feet anchor - see GuardAnimations), on first use: they are not in [GameWorld.allGuards].
 */
internal class CaptureSceneView(
    private val world: GameWorld,
    /** Behind the figure: the torch beams. */
    private val beamLayer: Container,
    /** In front of him, behind the player: the guards. */
    private val bodyLayer: Container,
    private val animations: GuardAnimationSet?,
    private val sounds: GameSounds,
    private val soundContext: kotlin.coroutines.CoroutineContext
) {
    private class Body(val guard: Guard, val container: Container, val sprite: Sprite?, val beam: LightConeView, val idleStart: Int) {
        val cone = VisionCone()
        /** Null until first drawn, so the first frame always picks its clip. */
        var walking: Boolean? = null
        var lastPhase = guard.walkPhase
    }

    private var bodies: List<Body> = emptyList()
    private var stepAlternate = false

    private fun build(scene: CaptureScene): List<Body> {
        return scene.guards.mapIndexed { i, g ->
            val cont = bodyLayer.container().xy(g.x, g.y)
            val sprite = if (animations == null) {
                cont.solidRect(g.width, g.height, korlibs.image.color.Colors.BLACK)
                null
            } else {
                cont.sprite(animations.idle, Anchor2D(0.5, GuardAnimations.SOURCE_FEET_Y / GuardAnimations.SOURCE_FRAME_HEIGHT)).also {
                    it.x = g.width / 2.0
                    it.scaleY = g.height / GuardAnimations.SOURCE_SILHOUETTE_HEIGHT
                }
            }
            Body(g, cont, sprite, LightConeView().addTo(beamLayer), idleStart = i * IDLE_STAGGER_FRAMES)
        }
    }

    fun update(sfxVolume: Float) {
        val scene = world.captureScene ?: return
        if (!scene.areGuardsIn) return
        if (bodies.isEmpty()) {
            bodies = build(scene)
            sounds.guardInvestigate.playSfx(soundContext, GameAudio.GUARD_INVESTIGATE_GAIN, sfxVolume, GameAudio.SfxFile.GUARD_INVESTIGATE)
        }
        for (b in bodies) {
            val g = b.guard
            b.container.xy(g.x, g.y)
            drawBody(b)
            if (b.cone.update(g.eyePosition, g.facingAngle, g.visionRange, g.visionFov, world.sightBlockers)) {
                b.beam.setBeam(b.cone.polygon, g.facingAngle, g.visionFov, g.visionRange, glowRadius = g.height * 0.08)
            }
            if (g.isWalking && GameAudio.STEP_PHASES.any { crossed(it, b.lastPhase, g.walkPhase) }) playStep(sfxVolume)
            b.lastPhase = g.walkPhase
        }
    }

    private fun drawBody(b: Body) {
        val g = b.guard
        val sprite = b.sprite ?: return
        val clips = animations ?: return
        val scale = g.height / GuardAnimations.SOURCE_SILHOUETTE_HEIGHT
        sprite.scaleX = if (g.facing >= 0.0) scale else -scale
        if (g.isWalking != b.walking) {
            b.walking = g.isWalking
            if (g.isWalking) {
                // Frames are set by hand below, off the distance he has walked.
                sprite.playAnimationLooped(clips.walk, 1_000_000.milliseconds)
                sprite.y = g.height
            } else {
                // Nor do they sway together once they have stopped.
                sprite.playAnimationLooped(clips.idle, GuardAnimations.IDLE_FRAME_TIME_MS.milliseconds, startFrame = b.idleStart)
                sprite.y = g.height + (GuardAnimations.SOURCE_FEET_Y - GuardAnimations.IDLE_FEET_Y) * scale
            }
        }
        if (g.isWalking) {
            sprite.setFrame((g.walkPhase * GuardAnimations.WALK_FRAMES).toInt().coerceIn(0, GuardAnimations.WALK_FRAMES - 1))
        }
    }

    private fun crossed(phase: Double, before: Double, after: Double): Boolean =
        if (after >= before) phase > before && phase <= after else phase > before || phase <= after

    /** At one level for all of them: the player is right above, and these steps are the scene's only warning. */
    private fun playStep(sfxVolume: Float) {
        stepAlternate = !stepAlternate
        if (stepAlternate) sounds.stepA.playSfx(soundContext, GameAudio.NPC_STEP_GAIN * STEP_HEARD, sfxVolume, GameAudio.SfxFile.STEP_A)
        else sounds.stepB.playSfx(soundContext, GameAudio.NPC_STEP_GAIN * STEP_HEARD, sfxVolume, GameAudio.SfxFile.STEP_B)
    }

    private companion object {
        const val STEP_HEARD = 0.4
        /** Between one guard's place in the idle sway and the next's, of its 94 frames. */
        const val IDLE_STAGGER_FRAMES = 31
    }
}
