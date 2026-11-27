package com.bjjewelllers.goldrate.navigation

import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ShowChart
import androidx.compose.material.icons.filled.Calculate
import androidx.compose.material.icons.filled.Call
import androidx.compose.material.icons.filled.CurrencyRupee
import androidx.compose.material.icons.filled.Dashboard
import androidx.compose.material.icons.filled.History
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.LocationOn
import androidx.compose.material.icons.filled.Menu
import androidx.compose.material.icons.filled.MoreHoriz
import androidx.compose.material.icons.filled.NotificationsActive
import androidx.compose.material.icons.filled.Public
import androidx.compose.material.icons.filled.Settings
import androidx.compose.ui.graphics.vector.ImageVector

sealed class Screen(
    val route: String,
    val title: String,
    val icon: ImageVector,
    @Suppress("unused")
    val inBottomNav: Boolean = true,
) {
    object Home : Screen("home", "Live Rates", Icons.Default.Dashboard)
    object Charts : Screen("charts", "Charts", Icons.AutoMirrored.Filled.ShowChart)
    object Calculator : Screen("calculator", "Calculator", Icons.Default.Calculate)
    object Contact : Screen("contact", "Contact", Icons.Default.Call)
    object Menu : Screen("menu", "Menu", Icons.Default.MoreHoriz)

    // Simplified Sidebar destinations
    object History : Screen("history", "Rate History", Icons.Default.History, inBottomNav = false)
    object Settings : Screen("settings", "Settings", Icons.Default.Settings, inBottomNav = false)
    object About : Screen("about", "About Us", Icons.Default.Info, inBottomNav = false)

    companion object {
        val bottomNavItems: List<Screen> by lazy {
            listOf(Home, Charts, Calculator, Contact, Menu)
        }
        val sidebarItems: List<Screen> by lazy {
            listOf(History, Settings, About)
        }
    }
}
