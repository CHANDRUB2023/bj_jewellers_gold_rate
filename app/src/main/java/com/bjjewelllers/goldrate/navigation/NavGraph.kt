package com.bjjewelllers.goldrate.navigation

import androidx.compose.runtime.Composable
import androidx.compose.ui.Modifier
import androidx.navigation.NavHostController
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import com.bjjewelllers.goldrate.ui.screens.about.AboutBjJewellersScreen
import com.bjjewelllers.goldrate.ui.screens.calculator.StandardCalculatorScreen
import com.bjjewelllers.goldrate.ui.screens.charts.AdvancedChartsScreen
import com.bjjewelllers.goldrate.ui.screens.contact.ContactUsScreen
import com.bjjewelllers.goldrate.ui.screens.history.PurchaseHistoryScreen
import com.bjjewelllers.goldrate.ui.screens.home.HomeDashboardScreen
import com.bjjewelllers.goldrate.ui.screens.settings.SettingsScreen

@Composable
fun NavGraph(
    navController: NavHostController,
    modifier: Modifier = Modifier,
) {
    NavHost(
        navController = navController,
        startDestination = Screen.Home.route,
        modifier = modifier,
    ) {
        composable(Screen.Home.route) {
            HomeDashboardScreen { screen ->
                navController.navigate(screen.route)
            }
        }
        composable(Screen.Charts.route) {
            AdvancedChartsScreen()
        }
        composable(Screen.Calculator.route) {
            StandardCalculatorScreen()
        }
        composable(Screen.Contact.route) {
            ContactUsScreen()
        }
        composable(Screen.History.route) {
            PurchaseHistoryScreen()
        }
        composable(Screen.Settings.route) {
            SettingsScreen()
        }
        composable(Screen.About.route) {
            AboutBjJewellersScreen()
        }
    }
}
