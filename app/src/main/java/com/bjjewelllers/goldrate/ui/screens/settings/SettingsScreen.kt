package com.bjjewelllers.goldrate.ui.screens.settings

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.height
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.OutlinedTextField
import androidx.compose.runtime.rememberCoroutineScope
import com.bjjewelllers.goldrate.data.remote.NetworkClient
import com.bjjewelllers.goldrate.data.repository.BullionRepository
import kotlinx.coroutines.launch
import com.bjjewelllers.goldrate.ui.components.FilterPill
import com.bjjewelllers.goldrate.ui.components.SectionHeader
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MarketRed
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceContainerLow
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate

@Composable
fun SettingsScreen() {
    val scope = rememberCoroutineScope()
    var selectedLanguage by remember { mutableStateOf("English") }
    var selectedUnitPref by remember { mutableStateOf("Sovereign (8g)") }
    var pushNotificationsEnabled by remember { mutableStateOf(value = true) }
    var rateChimeEnabled by remember { mutableStateOf(value = false) }

    var backendUrlInput by remember { mutableStateOf(NetworkClient.getBaseUrl()) }
    var connectionStatusMsg by remember { mutableStateOf("") }

    Column(
        modifier = Modifier
            .fillMaxSize()
            .background(ScaffoldBg)
            .verticalScroll(rememberScrollState())
            .padding(16.dp),
        verticalArrangement = Arrangement.spacedBy(16.dp),
    ) {
        // App Language Preference
        SectionHeader(
            title = "Language Preference",
            subtitle = "Choose app display language",
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(14.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                listOf("English", "Tamil (தமிழ்)").forEach { lang ->
                    FilterPill(
                        label = lang,
                        isSelected = selectedLanguage == lang,
                    ) {
                        selectedLanguage = lang
                    }
                }
            }
        }

        // Weight Unit Default Preference
        SectionHeader(
            title = "Default Weight Unit",
            subtitle = "Standard unit for rates display",
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Row(
                modifier = Modifier
                    .fillMaxWidth()
                    .padding(14.dp),
                horizontalArrangement = Arrangement.spacedBy(8.dp),
            ) {
                listOf("Grams (1g)", "Sovereign (8g)", "10 Grams", "Tola").forEach { unit ->
                    FilterPill(
                        label = unit,
                        isSelected = selectedUnitPref == unit,
                    ) {
                        selectedUnitPref = unit
                    }
                }
            }
        }

        // Push Notifications & Chime Toggles
        SectionHeader(
            title = "Notifications & Sound",
            subtitle = "Configure live alerts and rate audio chimes",
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(vertical = 8.dp)) {
                SettingToggleRow(
                    title = "Push Notifications",
                    subtitle = "Receive instant price alerts & market news",
                    isChecked = pushNotificationsEnabled,
                ) {
                    pushNotificationsEnabled = it
                }
                HorizontalDivider(color = SurfaceContainerLow)
                SettingToggleRow(
                    title = "Live Rate Update Chime",
                    subtitle = "Play sound when MCX rates refresh",
                    isChecked = rateChimeEnabled,
                ) {
                    rateChimeEnabled = it
                }
            }
        }

        // Backend Server Connection
        SectionHeader(
            title = "Backend Server Connection",
            subtitle = "Local FastAPI & PostgreSQL server link",
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Text(
                    text = "API Base URL (Emulator: 10.0.2.2:8000 | Wi-Fi: PC LAN IP)",
                    fontSize = 11.sp,
                    color = TextSecondarySlate,
                )
                Spacer(modifier = Modifier.height(6.dp))
                OutlinedTextField(
                    value = backendUrlInput,
                    onValueChange = { backendUrlInput = it },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                    singleLine = true,
                )
                Spacer(modifier = Modifier.height(10.dp))
                Button(
                    onClick = {
                        NetworkClient.setCustomBaseUrl(backendUrlInput)
                        scope.launch {
                            try {
                                val health = NetworkClient.apiService.getHealth()
                                if (health.isSuccessful) {
                                    connectionStatusMsg = "✓ Connected: ${health.body()?.app} (${health.body()?.database})"
                                    BullionRepository.refreshAll()
                                } else {
                                    connectionStatusMsg = "✗ Server returned HTTP ${health.code()}"
                                }
                            } catch (e: Exception) {
                                connectionStatusMsg = "✗ Connection failed: ${e.message}"
                            }
                        }
                    },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = MetallicGold),
                ) {
                    Text(text = "Apply & Test Connection", fontWeight = FontWeight.Bold)
                }
                if (connectionStatusMsg.isNotEmpty()) {
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = connectionStatusMsg,
                        fontSize = 11.sp,
                        fontWeight = FontWeight.SemiBold,
                        color = if (connectionStatusMsg.startsWith("✓")) BullionGreen else MarketRed,
                    )
                }
            }
        }
    }
}

@Composable
fun SettingToggleRow(
    title: String,
    subtitle: String,
    isChecked: Boolean,
    onToggle: (Boolean) -> Unit,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 14.dp, vertical = 10.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(text = title, fontSize = 14.sp, fontWeight = FontWeight.Bold, color = TextOnSurface)
            Text(text = subtitle, fontSize = 11.sp, color = TextSecondarySlate)
        }
        Switch(
            checked = isChecked,
            onCheckedChange = onToggle,
            colors = SwitchDefaults.colors(
                checkedThumbColor = MetallicGold,
                checkedTrackColor = SoftGoldBg,
            ),
        )
    }
}
