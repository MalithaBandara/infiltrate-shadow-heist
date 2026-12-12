package game.model

import kotlin.math.abs

/**
 * The end of level 9, played out once the player is in the exit ([LevelData.endsWithCapture]):
 * "all the lasers and bots stop and some guards come in the bottom part of the end and implies the
 * person on bottom got captured" (2026-12-10). It is where the figure level 10 goes looking for went.
 *
 *   POWER_CUT   every beam and bot goes dead (GameWorld does that as it starts this) and nothing
 *               moves for a beat: the player on the table, the figure on the floor under him.
 *   ARRIVING    only if the figure is not at his mark yet (a player quicker than the recording):
 *               he walks the rest of the way to it, from wherever he is in view or from its edge.
 *   CLOSING_IN  guards walk in along the floor from both sides. He looks one way, then the other,
 *               and goes down as the nearest reaches him.
 *   HELD        they stand over him, torches on him.
 *   DONE        the win card may come up.
 *
 * The level is already complete and saved by the time this starts; nothing in it can be lost or
 * skipped into a different result. Nobody detects anything: these guards are not in
 * [GameWorld.allGuards], so the eyes, ears and collision there never see them.
 *
 * [viewLeft]..[viewRight] is the stretch of the level on screen, which the guards walk in from
 * just outside of. The figure is driven through [EchoRunner.direct], so the scene draws him with
 * the same code that draws the replay.
 */
class CaptureScene(
    private val echo: EchoRunner,
    private val floorY: Double,
    private val viewLeft: Double,
    viewRight: Double
) {
    enum class Phase { POWER_CUT, ARRIVING, CLOSING_IN, HELD, DONE }

    var phase: Phase = Phase.POWER_CUT
        private set
    private var phaseTime = 0.0

    val isPlaying: Boolean get() = phase != Phase.DONE

    /** Where he is taken: the end of his recorded run. */
    val markX: Double = echo.recording.sampleAt(echo.recording.duration).x
    private val markCenterX = markX + EchoRunner.PLAYER_WIDTH / 2.0

    /**
     * Two from behind him, one from ahead. Each stops at his own post and stands there.
     *
     * No two walk alike ("dont make the two guards have exact walk cycles. thats very weird"). The
     * gait is driven by distance, so the same speed off the same foot is the same frame all the way
     * in: each has his own pace and sets off at his own point of the stride, and the rear one comes
     * from further back, so he is still walking when the first has stopped. Half a cycle apart
     * reads as in step too (the silhouette is near enough the same on either foot), so the pair on
     * the left is kept clear of that as well - see CaptureSceneTest before touching these.
     */
    val guards: List<Guard> = listOf(
        guardFromLeft(stopAhead = 0.0, startBehind = 0.0, speed = 140.0, strideStart = 0.0),
        guardFromLeft(stopAhead = GUARD_SPACING, startBehind = 55.0, speed = 138.0, strideStart = 0.36),
        guardFromRight(viewRight, speed = 143.0, strideStart = 0.86)
    )

    /** False until they are called in - the scene draws none of them before that. */
    val areGuardsIn: Boolean get() = phase == Phase.CLOSING_IN || phase == Phase.HELD || phase == Phase.DONE

    /** True once he is down between them. */
    val isCaught: Boolean get() = crouch >= 1.0

    private var figureX = markX
    /** A run that jumped into the exit was recorded ending in mid-air: he comes down first. */
    private var figureY = echo.y
    private val figureFloorY = floorY - EchoRunner.PLAYER_HEIGHT
    private var figureFacing = echo.facing
    /** 0 standing .. 1 down on his knees. */
    private var crouch = 0.0

    init {
        if (echo.state != EchoState.FINISHED) {
            // Somewhere short of it. In view he carries on from where he is seen to be; out of view
            // nobody can tell, so he is put just outside it.
            if (echo.x + EchoRunner.PLAYER_WIDTH >= viewLeft) {
                figureX = echo.x.coerceAtMost(markX)
            } else {
                figureX = viewLeft - EchoRunner.PLAYER_WIDTH - EDGE_MARGIN
                figureY = figureFloorY
            }
        }
    }

    private fun guardAt(x: Double, stopX: Double, facing: Double, speed: Double, strideStart: Double) = Guard(
        x = x, y = floorY - GUARD_HEIGHT, width = GUARD_WIDTH, height = GUARD_HEIGHT,
        patrolMinX = minOf(x, stopX), patrolMaxX = maxOf(x, stopX),
        speed = speed, facing = facing,
        visionRange = TORCH_RANGE,
        // His "patrol" is the one walk in: he holds the post at the end of it for good.
        patrolPauseDuration = Double.MAX_VALUE,
        walkPhaseAtStart = strideStart
    )

    private fun guardFromLeft(stopAhead: Double, startBehind: Double, speed: Double, strideStart: Double): Guard =
        guardAt(
            x = viewLeft - GUARD_WIDTH - EDGE_MARGIN - stopAhead - startBehind,
            stopX = markCenterX - GUARD_REACH - stopAhead - GUARD_WIDTH / 2.0,
            facing = 1.0, speed = speed, strideStart = strideStart
        )

    private fun guardFromRight(viewRight: Double, speed: Double, strideStart: Double): Guard =
        guardAt(x = viewRight + EDGE_MARGIN, stopX = markCenterX + GUARD_REACH - GUARD_WIDTH / 2.0, facing = -1.0, speed = speed, strideStart = strideStart)

    fun update(dt: Double) {
        phaseTime += dt
        figureY = (figureY + FALL_SPEED * dt).coerceAtMost(figureFloorY)
        when (phase) {
            Phase.POWER_CUT -> {
                if (phaseTime >= POWER_CUT_SECONDS) enter(if (figureX < markX) Phase.ARRIVING else Phase.CLOSING_IN)
            }
            Phase.ARRIVING -> {
                figureFacing = 1.0
                figureX = (figureX + FIGURE_SPEED * dt).coerceAtMost(markX)
                if (figureX >= markX) enter(Phase.CLOSING_IN)
            }
            Phase.CLOSING_IN -> {
                for (g in guards) g.update(dt)
                val nearest = guards.minOf { abs(it.center.x - markCenterX) }
                when {
                    nearest <= GIVES_UP_WITHIN || crouch > 0.0 -> crouch = (crouch + dt / CROUCH_SECONDS).coerceAtMost(1.0)
                    phaseTime >= LOOKS_AHEAD_AT -> figureFacing = 1.0
                    phaseTime >= LOOKS_BACK_AT -> figureFacing = -1.0
                }
                if (isCaught && guards.none { it.isWalking }) enter(Phase.HELD)
            }
            Phase.HELD -> if (phaseTime >= HELD_SECONDS) enter(Phase.DONE)
            Phase.DONE -> Unit
        }
        pose()
    }

    private fun enter(next: Phase) {
        phase = next
        phaseTime = 0.0
    }

    private fun pose() {
        var flags = if (figureY >= figureFloorY) RunSample.GROUNDED else 0
        if (figureFacing < 0.0) flags = flags or RunSample.FACING_LEFT
        if (crouch > 0.0) flags = flags or RunSample.CROUCHING
        echo.direct(
            RunSample(x = figureX, y = figureY, height = EchoRunner.PLAYER_HEIGHT, flags = flags, phase = crouch)
        )
    }

    companion object {
        const val POWER_CUT_SECONDS = 1.1
        const val HELD_SECONDS = 1.6
        /** When he turns to the guards behind him, and then to the one ahead, into CLOSING_IN. */
        private const val LOOKS_BACK_AT = 0.7
        private const val LOOKS_AHEAD_AT = 1.5
        private const val CROUCH_SECONDS = 0.6
        /** The player's own walking pace, near enough. */
        private const val FIGURE_SPEED = 135.0
        private const val FALL_SPEED = 320.0
        /** The sprite-sized guard's box (LEVEL_3_LAYOUT). */
        private const val GUARD_WIDTH = 30.0
        private const val GUARD_HEIGHT = 96.0
        /** Centre to centre from him to the nearest guard on each side: clear of the held-out torch. */
        const val GUARD_REACH = 74.0
        private const val GUARD_SPACING = 62.0
        private const val GIVES_UP_WITHIN = 150.0
        private const val TORCH_RANGE = 190.0
        /** Outside the view by the length of a held-out torch arm, so nobody pops in at the edge. */
        private const val EDGE_MARGIN = 40.0
    }
}
