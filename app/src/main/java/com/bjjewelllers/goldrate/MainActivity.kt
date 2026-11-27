package com.bjjewelllers.goldrate

import android.os.Bundle
import androidx.activity.ComponentActivity
import androidx.activity.compose.setContent
import androidx.activity.enableEdgeToEdge
import androidx.compose.foundation.Image
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material3.DrawerValue
import androidx.compose.material3.ExperimentalMaterial3Api
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.ModalDrawerSheet
import androidx.compose.material3.ModalNavigationDrawer
import androidx.compose.material3.NavigationDrawerItem
import androidx.compose.material3.NavigationDrawerItemDefaults
import androidx.compose.material3.Scaffold
import androidx.compose.material3.Text
import androidx.compose.material3.TopAppBar
import androidx.compose.material3.TopAppBarDefaults
import androidx.compose.material3.rememberDrawerState
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.splashscreen.SplashScreen.Companion.installSplashScreen
import androidx.navigation.NavGraph.Companion.findStartDestination
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import com.bjjewelllers.goldrate.data.local.DeviceAuthManager
import com.bjjewelllers.goldrate.navigation.NavGraph
import com.bjjewelllers.goldrate.navigation.Screen
import com.bjjewelllers.goldrate.ui.components.BjBottomNavigation
import com.bjjewelllers.goldrate.ui.components.BjTopAppBar
import com.bjjewelllers.goldrate.ui.screens.activation.DeviceActivationScreen
import com.bjjewelllers.goldrate.ui.screens.calculator.StandardCalculatorScreen
import com.bjjewelllers.goldrate.ui.theme.BjJewellersTheme
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.SecondaryContainerGold
import kotlinx.coroutines.launch

class MainActivity : ComponentActivity() {
    override fun onCreate(savedInstanceState: Bundle?) {
        installSplashScreen()
        super.onCreate(savedInstanceState)
        enableEdgeToEdge()
        DeviceAuthManager.init(this)
        setContent {
            BjJewellersTheme {
                val context = LocalContext.current
                var isActivated by remember { mutableStateOf(DeviceAuthManager.isActivated(context)) }
                var showOfflineCalculatorOnly by remember { mutableStateOf(false) }

                LaunchedEffect(Unit) {
                    DeviceAuthManager.activationStateFlow.collect { activated ->
                        isActivated = activated
                    }
                }

                if (isActivated) {
                    MainAppScreen()
                } else if (showOfflineCalculatorOnly) {
                    OfflineCalculatorContainer(
                        onBackToActivation = { showOfflineCalculatorOnly = false },
                    )
                } else {
                    DeviceActivationScreen(
                        onActivationSuccess = {
                            isActivated = true
                        },
                        onOpenCalculator = {
                            showOfflineCalculatorOnly = true
                        },
                    )
                }
            }
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun OfflineCalculatorContainer(onBackToActivation: () -> Unit) {
    Scaffold(
        topBar = {
            TopAppBar(
                title = {
                    Column {
                        Text(
                            text = "OFFLINE CALCULATOR",
                            color = SecondaryContainerGold,
                            fontSize = 14.sp,
                            fontWeight = FontWeight.Bold,
                        )
                        Text(
                            text = "BJ JEWELLERS (No Activation Required)",
                            color = Color.White.copy(alpha = 0.7f),
                            fontSize = 10.sp,
                        )
                    }
                },
                navigationIcon = {
                    IconButton(onClick = onBackToActivation) {
                        Icon(
                            imageVector = Icons.AutoMirrored.Filled.ArrowBack,
                            contentDescription = "Back to Activation",
                            tint = SecondaryContainerGold,
                        )
                    }
                },
                colors = TopAppBarDefaults.topAppBarColors(
                    containerColor = PrimaryContainerNavy,
                ),
            )
        },
    ) { innerPadding ->
        Column(
            modifier = Modifier.padding(innerPadding),
        ) {
            StandardCalculatorScreen()
        }
    }
}

@Composable
fun MainAppScreen() {
    val navController = rememberNavController()
    val drawerState = rememberDrawerState(initialValue = DrawerValue.Closed)
    val scope = rememberCoroutineScope()

    val navBackStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = navBackStackEntry?.destination?.route

    val allScreens = listOf(
        Screen.Home,
        Screen.Charts,
        Screen.Calculator,
        Screen.Contact,
        Screen.History,
        Screen.Settings,
        Screen.About,
    )

    val currentScreenTitle = allScreens.find { it.route == currentRoute }?.title ?: "Home"

    ModalNavigationDrawer(
        drawerState = drawerState,
        drawerContent = {
            ModalDrawerSheet(
                drawerContainerColor = PrimaryContainerNavy,
            ) {
                Column(
                    modifier = Modifier
                        .fillMaxWidth()
                        .padding(20.dp),
                ) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Image(
                            painter = painterResource(id = R.drawable.ic_bj_monogram),
                            contentDescription = "BJ Jewellers Logo",
                            modifier = Modifier
                                .size(44.dp)
                                .clip(RoundedCornerShape(8.dp)),
                        )
                        Spacer(modifier = Modifier.width(12.dp))
                        Column {
                            Text(
                                text = "BJ JEWELLERS",
                                color = SecondaryContainerGold,
                                fontSize = 16.sp,
                                fontWeight = FontWeight.Bold,
                                letterSpacing = 1.sp,
                            )
                            Text(
                                text = "Gold Ornaments Manufacturers",
                                color = Color.White.copy(alpha = 0.7f),
                                fontSize = 11.sp,
                            )
                        }
                    }
                }

                HorizontalDivider(color = Color.White.copy(alpha = 0.15f))
                Spacer(modifier = Modifier.height(10.dp))

                Screen.sidebarItems.forEach { screen ->
                    val isSelected = currentRoute == screen.route
                    NavigationDrawerItem(
                        label = {
                            Text(
                                text = screen.title,
                                color = if (isSelected) PrimaryContainerNavy else Color.White,
                                fontWeight = if (isSelected) FontWeight.Bold else FontWeight.Normal,
                            )
                        },
                        icon = {
                            Icon(
                                imageVector = screen.icon,
                                contentDescription = screen.title,
                                tint = if (isSelected) PrimaryContainerNavy else SecondaryContainerGold,
                            )
                        },
                        selected = isSelected,
                        onClick = {
                            scope.launch { drawerState.close() }
                            navController.navigate(screen.route) {
                                popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                                launchSingleTop = true
                                restoreState = true
                            }
                        },
                        colors = NavigationDrawerItemDefaults.colors(
                            selectedContainerColor = SecondaryContainerGold,
                        ),
                        modifier = Modifier.padding(horizontal = 12.dp, vertical = 4.dp),
                    )
                }
            }
        },
    ) {
        Scaffold(
            topBar = {
                BjTopAppBar(
                    currentScreenTitle = currentScreenTitle,
                    onMenuClick = {
                        scope.launch { drawerState.open() }
                    },
                ) {
                    scope.launch { drawerState.open() }
                }
            },
            bottomBar = {
                BjBottomNavigation(
                    currentRoute = currentRoute,
                ) { screen ->
                    if (screen == Screen.Menu) {
                        scope.launch { drawerState.open() }
                    } else {
                        navController.navigate(screen.route) {
                            popUpTo(navController.graph.findStartDestination().id) { saveState = true }
                            launchSingleTop = true
                            restoreState = true
                        }
                    }
                }
            },
        ) { innerPadding ->
            NavGraph(
                navController = navController,
                modifier = Modifier.padding(innerPadding),
            )
        }
    }
}
