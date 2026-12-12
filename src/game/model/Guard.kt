package game.model

import kotlin.math.PI
import kotlin.math.abs

enum class GuardState {
    PATROL,
    INVESTIGATING
}

data class Guard(
    var x: Double,
    var y: Double,
    val width: Double = 26.0,
    val height: Double = 48.0,
    val patrolMinX: Double,
    val patrolMaxX: Double,
    var speed: Double = 70.0,
    var facing: Double = 1.0,
    var visionRange: Double = 260.0,
    var visionFov: Double = 60.0 * (PI / 180.0), // 60 degrees in radians
    var investigateDuration: Double = 2.5,
    var investigatePauseDuration: Double = 2.0,
    /**
     * How long the guard stands at each end of his patrol before turning back. 0 (every guard
     * before level 3's) turns on the spot the frame he arrives. With a pause he holds his
     * arriving facing for the whole dwell, so a post at the right end of the route is watched
     * to the right - see LEVEL_3_LAYOUT for the beat that builds on this.
     */
    val patrolPauseDuration: Double = 0.0,
    /**
     * Keeps him rooted at his spawn point - not patrolling, not even the initial walk off it -
     * until GameWorld sees the player crouch for the first time. For a guard stationed right by
     * an early crouch-to-hide tutorial, this is what actually guarantees he's standing at his
     * post (not mid-route somewhere unpredictable) for the player's very first attempt, instead
     * of leaving it to patrol timing luck.
     */
    val holdUntilPlayerCrouches: Boolean = false,
    /**
     * Tilts the cone down from dead level, in radians - 0 (every guard before level 3's overwatch
     * pair) keeps the old perfectly horizontal facingAngle. A guard perched up on something,
     * meant to actually watch the ground below rather than the far horizon, wants this positive:
     * see facingAngle for how it's applied per direction, and LEVEL_3_LAYOUT's overwatchGuard1/2
     * for the beat that needs it.
     */
    var visionTilt: Double = 0.0,
    /** See GuardSpawn.catchTimeScale. */
    val catchTimeScale: Double = 1.0,
    /**
     * Where in his walk cycle (0..1) he sets off. 0 for everyone who walks alone; guards walking
     * together each take their own, or they march in step ([CaptureScene]).
     */
    val walkPhaseAtStart: Double = 0.0
) {
    var state: GuardState = GuardState.PATROL
        private set

    var patrolFacing: Double = facing
        private set

    var targetInvestigateX: Double = x
        private set

    var isAtInvestigateTarget: Boolean = true
        private set

    var investigateTimer: Double = 0.0
        private set

    var investigatePauseTimer: Double = 0.0
        private set

    var investigatedFromNoise: Boolean = false
        private set

    /** Time left standing at a patrol post before turning back; 0 while walking. */
    var patrolPauseTimer: Double = 0.0
        private set

    /** The facing to take when the current post dwell ends. */
    private var facingAfterPause: Double = facing

    /**
     * True on a frame the guard actually moved along his route - what GameplayScene keys the
     * walk animation on. False while dwelling at a post, investigating, blocked, or at speed 0.
     */
    var isWalking: Boolean = false
        private set

    /**
     * 0..1 through his walk cycle: one cycle per [WALK_STRIDE_PER_HEIGHT] heights walked, from
     * [walkPhaseAtStart] each time he sets off. GameplayScene draws the walk frame from it, and GameWorld reads where
     * his weight is from it ([GuardWalkStance]) - one number, so the two cannot disagree.
     */
    var walkPhase: Double = walkPhaseAtStart
        private set

    val bounds: Rect get() = Rect(x, y, width, height)
    val center: Vec2d get() = Vec2d(x + width / 2.0, y + height / 2.0)

    // y grows downward, so a positive angle rotates toward the ground: tilting down from level
    // means moving *toward* PI/2 from either horizontal, i.e. adding it facing right and
    // subtracting it facing left.
    val facingAngle: Double
        get() = if (facing >= 0.0) visionTilt else PI - visionTilt

    /**
     * Where the vision cone starts: the lens of the torch he holds out at arm's length, not his
     * eyes. The sprite is drawn with its standing silhouette scaled to [height] and its body
     * centred on the hitbox (see GuardAnimations), so the lens is a fixed fraction of the height
     * ahead of the centre column and above the feet - the two constants below, measured off the
     * plates by tools/art/prep_guard.py. Detection and the drawn beam both start here, so what
     * the player sees lit is what can see them.
     */
    val eyePosition: Vec2d
        get() = Vec2d(
            x + width / 2.0 + (if (facing >= 0.0) 1.0 else -1.0) * TORCH_AHEAD_PER_HEIGHT * height,
            y + height - TORCH_ABOVE_FEET_PER_HEIGHT * height
        )

    companion object {
        /** Torch lens ahead of the body's centre column, as a fraction of the standing height. */
        const val TORCH_AHEAD_PER_HEIGHT = 0.29
        /** Torch lens above the feet, as a fraction of the standing height. */
        const val TORCH_ABOVE_FEET_PER_HEIGHT = 0.56

        /**
         * Ground covered by one walk cycle, per unit of standing height - the measured planted
         * stride. Here rather than in GuardAnimations because [walkPhase] is the model's; the
         * reasoning (and why it must not be pulled down) is on GuardAnimations.WALK_STRIDE_PER_HEIGHT.
         */
        const val WALK_STRIDE_PER_HEIGHT = 0.53
    }

    fun startInvestigating(targetX: Double, moveTowards: Boolean = false) {
        if (state == GuardState.PATROL) {
            patrolFacing = facing
        }
        state = GuardState.INVESTIGATING
        investigatedFromNoise = false
        targetInvestigateX = targetX
        isAtInvestigateTarget = true
        investigateTimer = 0.0
        investigatePauseTimer = 0.0
        if (targetInvestigateX > center.x) {
            facing = 1.0
        } else if (targetInvestigateX < center.x) {
            facing = -1.0
        }
    }

    fun onNoiseHeard(noiseX: Double) {
        if (state == GuardState.PATROL) {
            patrolFacing = facing
        }
        state = GuardState.INVESTIGATING
        investigatedFromNoise = true
        targetInvestigateX = noiseX
        isAtInvestigateTarget = true
        investigateTimer = 0.0
        investigatePauseTimer = 0.0
        if (noiseX > center.x) {
            facing = 1.0
        } else if (noiseX < center.x) {
            facing = -1.0
        }
    }

    fun onVisualLost(lastSeenX: Double) {
        startInvestigating(lastSeenX, moveTowards = false)
    }

    fun onPlayerSpottedWhileInvestigating(playerX: Double) {
        targetInvestigateX = playerX
        isAtInvestigateTarget = true
        investigateTimer = 0.0
        investigatedFromNoise = false
        if (targetInvestigateX > center.x) {
            facing = 1.0
        } else if (targetInvestigateX < center.x) {
            facing = -1.0
        }
    }

    fun returnToPatrol() {
        state = GuardState.PATROL
        investigatedFromNoise = false
        isAtInvestigateTarget = true
        investigateTimer = 0.0
        investigatePauseTimer = 0.0
        patrolPauseTimer = 0.0

        // Resume original route
        when {
            x <= patrolMinX -> {
                facing = 1.0
                patrolFacing = 1.0
            }
            x >= patrolMaxX -> {
                facing = -1.0
                patrolFacing = -1.0
            }
            else -> {
                facing = patrolFacing
            }
        }
    }

    private val spawnX: Double = x
    private val spawnFacing: Double = facing

    /**
     * Back to where and how he started. Level 11 needs it: its doors shut guards into parts of
     * their route, so a restart that left him wherever he had been locked would start the level
     * from a different puzzle.
     */
    fun resetToSpawn() {
        placeAt(spawnX, spawnFacing)
    }

    /** Puts him at [x], facing [facing], patrolling - a checkpoint restoring where he was. */
    fun placeAt(x: Double, facing: Double) {
        this.x = x
        this.facing = facing
        patrolFacing = facing
        returnToPatrol()
        this.facing = facing
        patrolFacing = facing
    }

    fun update(dt: Double, obstacles: List<Rect> = emptyList()) {
        val wasWalking = isWalking
        val before = x
        isWalking = false
        when (state) {
            GuardState.PATROL -> updatePatrol(dt, obstacles)
            GuardState.INVESTIGATING -> updateInvestigating(dt)
        }
        if (isWalking) {
            if (!wasWalking) walkPhase = walkPhaseAtStart
            walkPhase = (walkPhase + abs(x - before) / (height * WALK_STRIDE_PER_HEIGHT)) % 1.0
        }
    }

    private fun updatePatrol(dt: Double, obstacles: List<Rect>) {
        if (patrolPauseTimer > 0.0) {
            patrolPauseTimer -= dt
            if (patrolPauseTimer <= 0.0) {
                patrolPauseTimer = 0.0
                facing = facingAfterPause
                patrolFacing = facing
            }
            return
        }

        val before = x
        val targetX = x + facing * speed * dt
        val blocker = obstacles.firstOrNull { it.intersects(Rect(targetX, y, width, height)) }

        x = if (blocker != null) {
            val clampedX = if (facing > 0.0) blocker.left - width else blocker.right
            facing = -facing
            clampedX
        } else {
            targetX
        }
        patrolFacing = facing

        if (facing > 0.0 && x >= patrolMaxX) {
            x = patrolMaxX
            turnAtPost(-1.0)
        } else if (facing < 0.0 && x <= patrolMinX) {
            x = patrolMinX
            turnAtPost(1.0)
        }
        isWalking = x != before
    }

    /** Reached the end of the route: turn now, or stand the dwell out first and turn after. */
    private fun turnAtPost(newFacing: Double) {
        if (patrolPauseDuration > 0.0) {
            patrolPauseTimer = patrolPauseDuration
            facingAfterPause = newFacing
        } else {
            facing = newFacing
            patrolFacing = newFacing
        }
    }

    private fun updateInvestigating(dt: Double) {
        investigateTimer += dt

        if (investigateTimer >= investigateDuration) {
            returnToPatrol()
        }
    }
}
