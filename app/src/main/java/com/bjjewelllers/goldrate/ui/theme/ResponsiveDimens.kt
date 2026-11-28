@file:Suppress("unused")

package com.bjjewelllers.goldrate.ui.theme

import androidx.compose.foundation.layout.widthIn
import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalConfiguration
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp

/**
 * BJ JEWELLERS Centralized Responsive Design System Tokens
 * Standard spacing scale: 4dp, 8dp, 12dp, 16dp, 20dp, 24dp, 32dp
 */
object AppSpacing {
    val xxs: Dp = 2.dp
    val xs: Dp = 4.dp
    val sm: Dp = 8.dp
    val md: Dp = 12.dp
    val lg: Dp = 16.dp
    val xl: Dp = 20.dp
    val xxl: Dp = 24.dp
    val xxxl: Dp = 32.dp

    // Screen content horizontal padding
    val screenHorizontalCompact: Dp = 12.dp
    val screenHorizontalMedium: Dp = 16.dp
    val screenHorizontalExpanded: Dp = 24.dp

    // Bottom navigation clear spacer
    val bottomNavSpacer: Dp = 80.dp
    val bottomFabSpacer: Dp = 96.dp
}

object AppRadius {
    val xs: Dp = 4.dp
    val sm: Dp = 6.dp
    val md: Dp = 8.dp
    val lg: Dp = 12.dp
    val xl: Dp = 14.dp
    val xxl: Dp = 16.dp
    val round: Dp = 999.dp
}

object AppTouchTarget {
    // Accessibility minimum touch target (Android guideline: 48dp)
    val minSize: Dp = 48.dp
    val iconButtonSize: Dp = 48.dp
    val compactButtonHeight: Dp = 38.dp
    val standardButtonHeight: Dp = 48.dp
}

object AppIconSize {
    val xs: Dp = 12.dp
    val sm: Dp = 16.dp
    val md: Dp = 20.dp
    val lg: Dp = 24.dp
    val xl: Dp = 28.dp
    val xxl: Dp = 36.dp
    val logoHeader: Dp = 36.dp
    val logoSplash: Dp = 72.dp
}

enum class WindowSizeClassType {
    COMPACT,   // < 600dp (standard portrait phones)
    MEDIUM,    // 600dp - 840dp (foldables, small tablets, landscape phones)
    EXPANDED   // > 840dp (large tablets, desktop)
}

@Composable
fun rememberWindowSizeClass(): WindowSizeClassType {
    val configuration = LocalConfiguration.current
    val screenWidth = configuration.screenWidthDp
    return when {
        screenWidth < 600 -> WindowSizeClassType.COMPACT
        screenWidth < 840 -> WindowSizeClassType.MEDIUM
        else -> WindowSizeClassType.EXPANDED
    }
}

@Composable
fun getResponsiveScreenPadding(): Dp {
    val windowSize = rememberWindowSizeClass()
    return when (windowSize) {
        WindowSizeClassType.COMPACT -> AppSpacing.screenHorizontalCompact
        WindowSizeClassType.MEDIUM -> AppSpacing.screenHorizontalMedium
        WindowSizeClassType.EXPANDED -> AppSpacing.screenHorizontalExpanded
    }
}

/**
 * Modifier to ensure content does not stretch awkwardly on wide screens (tablets/foldables)
 */
fun Modifier.responsiveContentWidth(maxWidth: Dp = 720.dp): Modifier {
    return this.widthIn(max = maxWidth)
}
