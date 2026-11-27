package com.bjjewelllers.goldrate.ui.theme

import android.app.Activity
import android.os.Build
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.darkColorScheme
import androidx.compose.material3.dynamicDarkColorScheme
import androidx.compose.material3.dynamicLightColorScheme
import androidx.compose.material3.lightColorScheme
import androidx.compose.runtime.Composable
import androidx.compose.runtime.SideEffect
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalView
import androidx.core.view.WindowCompat

private val LightColorScheme = lightColorScheme(
    primary = PrimaryNavy,
    onPrimary = OnPrimaryNavy,
    primaryContainer = PrimaryContainerNavy,
    onPrimaryContainer = OnPrimaryContainerNavy,
    secondary = SecondaryGold,
    onSecondary = OnPrimaryNavy,
    secondaryContainer = SecondaryContainerGold,
    onSecondaryContainer = OnSecondaryContainerGold,
    tertiary = TertiaryDark,
    onTertiary = OnPrimaryNavy,
    tertiaryContainer = TertiaryContainer,
    onTertiaryContainer = OnTertiaryContainer,
    background = ScaffoldBg,
    onBackground = TextOnSurface,
    surface = SurfaceLowest,
    onSurface = TextOnSurface,
    surfaceVariant = SurfaceContainerHighest,
    onSurfaceVariant = TextOnSurfaceVariant,
    outline = BorderOutline,
    outlineVariant = BorderOutlineVariant,
    error = MarketRed,
    onError = OnPrimaryNavy,
    errorContainer = MarketRedBg,
    onErrorContainer = MarketRed,
)

private val DarkColorScheme = darkColorScheme(
    primary = MetallicGold,
    onPrimary = PrimaryNavy,
    primaryContainer = PrimaryContainerNavy,
    onPrimaryContainer = OnPrimaryContainerNavy,
    secondary = SecondaryContainerGold,
    onSecondary = OnSecondaryContainerGold,
    background = PrimaryNavy,
    onBackground = OnPrimaryNavy,
    surface = PrimaryContainerNavy,
    onSurface = OnPrimaryNavy,
)

@Composable
fun BjJewellersTheme(
    darkTheme: Boolean = isSystemInDarkTheme(),
    dynamicColor: Boolean = false,
    content: @Composable () -> Unit,
) {
    val colorScheme = when {
        dynamicColor && (Build.VERSION.SDK_INT >= Build.VERSION_CODES.S) -> {
            val context = LocalContext.current
            if (darkTheme) dynamicDarkColorScheme(context) else dynamicLightColorScheme(context)
        }
        darkTheme -> DarkColorScheme
        else -> LightColorScheme
    }

    val view = LocalView.current
    if (!view.isInEditMode) {
        SideEffect {
            val window = (view.context as Activity).window
            @Suppress("DEPRECATION")
            window.statusBarColor = PrimaryContainerNavy.toArgb()
            WindowCompat.getInsetsController(window, view).isAppearanceLightStatusBars = false
        }
    }

    MaterialTheme(
        colorScheme = colorScheme,
        typography = Typography,
        content = content,
    )
}
