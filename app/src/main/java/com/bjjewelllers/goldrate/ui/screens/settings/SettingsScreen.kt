package com.bjjewelllers.goldrate.ui.screens.settings

import android.content.ClipData
import android.content.ClipboardManager
import android.content.Context
import android.content.Intent
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.CheckCircle
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.Info
import androidx.compose.material.icons.filled.Refresh
import androidx.compose.material.icons.filled.Security
import androidx.compose.material.icons.filled.SystemUpdate
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.data.local.DeviceAuthManager
import com.bjjewelllers.goldrate.data.remote.NetworkClient
import com.bjjewelllers.goldrate.data.remote.UpdateManifestDto
import com.bjjewelllers.goldrate.data.repository.BullionRepository
import com.bjjewelllers.goldrate.ui.components.FilterPill
import com.bjjewelllers.goldrate.ui.components.SectionHeader
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MarketRed
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SecondaryContainerGold
import com.bjjewelllers.goldrate.ui.theme.SoftGoldBg
import com.bjjewelllers.goldrate.ui.theme.SurfaceContainerLow
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate
import kotlinx.coroutines.launch

@Composable
fun SettingsScreen() {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()

    var selectedLanguage by remember { mutableStateOf("English") }
    var selectedUnitPref by remember { mutableStateOf("Sovereign (8g)") }
    var pushNotificationsEnabled by remember { mutableStateOf(value = true) }
    var rateChimeEnabled by remember { mutableStateOf(value = false) }

    var isCheckingUpdate by remember { mutableStateOf(false) }
    var updateManifest by remember { mutableStateOf<UpdateManifestDto?>(null) }
    var showUpdateDialog by remember { mutableStateOf(false) }

    val packageInfo = remember {
        try {
            if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.TIRAMISU) {
                context.packageManager.getPackageInfo(context.packageName, android.content.pm.PackageManager.PackageInfoFlags.of(0))
            } else {
                @Suppress("DEPRECATION")
                context.packageManager.getPackageInfo(context.packageName, 0)
            }
        } catch (e: Exception) {
            null
        }
    }
    val appVersionName = packageInfo?.versionName ?: "1.0.1"
    val appVersionCode = if (android.os.Build.VERSION.SDK_INT >= android.os.Build.VERSION_CODES.P) {
        packageInfo?.longVersionCode?.toInt() ?: 2
    } else {
        @Suppress("DEPRECATION")
        packageInfo?.versionCode ?: 2
    }
    val deviceId = remember { DeviceAuthManager.getDeviceId(context) }
    val activationStatus = remember { DeviceAuthManager.getStatus(context) }
    val isDebug = remember { (context.applicationInfo.flags and android.content.pm.ApplicationInfo.FLAG_DEBUGGABLE) != 0 }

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
        // App Version & Secure Access Status
        SectionHeader(
            title = "Device & App Access",
            subtitle = "Registration status, security token and official release",
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column {
                        Text(text = "BJ JEWELLERS", fontSize = 15.sp, fontWeight = FontWeight.Bold, color = PrimaryContainerNavy)
                        Text(text = "Version $appVersionName (Build $appVersionCode) • Production", fontSize = 11.sp, color = TextSecondarySlate)
                    }
                    Card(
                        shape = RoundedCornerShape(6.dp),
                        colors = CardDefaults.cardColors(
                            containerColor = if (activationStatus == "ACTIVE") BullionGreen.copy(alpha = 0.15f) else SoftGoldBg,
                        ),
                    ) {
                        Text(
                            text = if (activationStatus == "ACTIVE") "ACTIVATED" else "DEVICE LINKED",
                            fontSize = 11.sp,
                            fontWeight = FontWeight.Bold,
                            color = if (activationStatus == "ACTIVE") BullionGreen else MetallicGold,
                            modifier = Modifier.padding(horizontal = 10.dp, vertical = 4.dp),
                        )
                    }
                }

                HorizontalDivider(modifier = Modifier.padding(vertical = 10.dp), color = SurfaceContainerLow)

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.SpaceBetween,
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Column(modifier = Modifier.weight(1f)) {
                        Text(text = "Installation ID", fontSize = 10.sp, color = TextSecondarySlate, fontWeight = FontWeight.SemiBold)
                        Text(text = deviceId, fontSize = 10.sp, color = TextOnSurface, maxLines = 1)
                    }
                    OutlinedButton(
                        onClick = {
                            val clipboard = context.getSystemService(Context.CLIPBOARD_SERVICE) as ClipboardManager
                            val clip = ClipData.newPlainText("BJ Device ID", deviceId)
                            clipboard.setPrimaryClip(clip)
                            Toast.makeText(context, "Installation ID copied to clipboard", Toast.LENGTH_SHORT).show()
                        },
                        shape = RoundedCornerShape(6.dp),
                        contentPadding = androidx.compose.foundation.layout.PaddingValues(horizontal = 8.dp, vertical = 4.dp),
                    ) {
                        Icon(imageVector = Icons.Default.ContentCopy, contentDescription = "Copy", modifier = Modifier.size(12.dp))
                        Spacer(modifier = Modifier.width(4.dp))
                        Text(text = "Copy ID", fontSize = 10.sp)
                    }
                }

                Spacer(modifier = Modifier.height(12.dp))

                Button(
                    onClick = {
                        isCheckingUpdate = true
                        scope.launch {
                            try {
                                val resp = NetworkClient.apiService.checkUpdate(appVersionCode)
                                if (resp.isSuccessful && resp.body() != null) {
                                    val manifest = resp.body()!!
                                    if (manifest.updateAvailable) {
                                        val isValidSig = com.bjjewelllers.goldrate.data.local.UpdateVerifier.verifyManifestSignature(manifest)
                                        if (isValidSig) {
                                            updateManifest = manifest
                                            showUpdateDialog = true
                                        } else {
                                            Toast.makeText(context, "Security Alert: Update manifest signature verification failed!", Toast.LENGTH_LONG).show()
                                        }
                                    } else {
                                        Toast.makeText(context, "App is up to date (Version $appVersionName)", Toast.LENGTH_SHORT).show()
                                    }
                                } else {
                                    Toast.makeText(context, "App is up to date (Version $appVersionName)", Toast.LENGTH_SHORT).show()
                                }
                            } catch (e: Exception) {
                                Toast.makeText(context, "App is up to date (Version $appVersionName)", Toast.LENGTH_SHORT).show()
                            } finally {
                                isCheckingUpdate = false
                            }
                        }
                    },
                    enabled = !isCheckingUpdate,
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = MetallicGold),
                ) {
                    if (isCheckingUpdate) {
                        CircularProgressIndicator(
                            color = PrimaryContainerNavy,
                            modifier = Modifier.size(18.dp),
                            strokeWidth = 2.dp,
                        )
                    } else {
                        Icon(
                            imageVector = Icons.Default.SystemUpdate,
                            contentDescription = "Update",
                            tint = PrimaryContainerNavy,
                            modifier = Modifier.size(16.dp),
                        )
                        Spacer(modifier = Modifier.width(8.dp))
                        Text(
                            text = "Check for Updates",
                            color = PrimaryContainerNavy,
                            fontWeight = FontWeight.Bold,
                            fontSize = 13.sp,
                        )
                    }
                }
            }
        }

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

        // Market Rates Sync Action
        SectionHeader(
            title = "Market Rates Sync",
            subtitle = "Manually refresh all Coimbatore, Chennai and IBJA feeds",
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Button(
                    onClick = {
                        BullionRepository.refreshAll()
                        Toast.makeText(context, "Refreshing market rates...", Toast.LENGTH_SHORT).show()
                    },
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                    colors = ButtonDefaults.buttonColors(containerColor = PrimaryContainerNavy),
                ) {
                    Icon(imageVector = Icons.Default.Refresh, contentDescription = "Refresh", tint = MetallicGold, modifier = Modifier.size(16.dp))
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(text = "Refresh Market Rates", color = MetallicGold, fontWeight = FontWeight.Bold, fontSize = 13.sp)
                }
            }
        }

        // Developer Settings (ONLY visible in DEBUG builds)
        if (isDebug) {
            SectionHeader(
                title = "Developer Settings (Debug Only)",
                subtitle = "Manual server connection (Hidden in Production Release)",
            )
            Card(
                modifier = Modifier.fillMaxWidth(),
                shape = RoundedCornerShape(12.dp),
                colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
                border = BorderStroke(1.dp, CardBorderStroke),
            ) {
                Column(modifier = Modifier.padding(14.dp)) {
                    Text(
                        text = "API Base URL:",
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
                    Spacer(modifier = Modifier.height(8.dp))
                    Row(
                        modifier = Modifier.fillMaxWidth(),
                        horizontalArrangement = Arrangement.spacedBy(8.dp),
                    ) {
                        OutlinedButton(
                            onClick = { backendUrlInput = "http://localhost:8000/" },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(6.dp),
                        ) {
                            Text(text = "USB Tunnel", fontSize = 10.sp)
                        }
                        OutlinedButton(
                            onClick = { backendUrlInput = "http://172.18.6.62:8000/" },
                            modifier = Modifier.weight(1f),
                            shape = RoundedCornerShape(6.dp),
                        ) {
                            Text(text = "Wi-Fi Hotspot", fontSize = 10.sp)
                        }
                    }
                    Spacer(modifier = Modifier.height(10.dp))
                    Button(
                        onClick = {
                            NetworkClient.setCustomBaseUrl(backendUrlInput)
                            scope.launch {
                                try {
                                    val health = NetworkClient.apiService.getHealth()
                                    if (health.isSuccessful) {
                                        connectionStatusMsg = "✓ Connected: ${health.body()?.app}"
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

        // Enterprise & Legal
        SectionHeader(
            title = "Enterprise & Legal",
            subtitle = "Official registration, terms and support",
        )
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(12.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.dp, CardBorderStroke),
        ) {
            Column(modifier = Modifier.padding(14.dp)) {
                Text(text = "BALAMURUGAN JEWEL MANUFACTURERS", fontSize = 13.sp, fontWeight = FontWeight.Bold, color = PrimaryContainerNavy)
                Text(text = "Gold Ornaments Manufacturers, Coimbatore (Est. 2010)", fontSize = 11.sp, color = TextSecondarySlate)
                Text(text = "MSME Udyam: UDYAM-TN-03-0020333 (NIC: 32111)", fontSize = 10.sp, color = TextSecondarySlate)

                Spacer(modifier = Modifier.height(12.dp))

                Row(
                    modifier = Modifier.fillMaxWidth(),
                    horizontalArrangement = Arrangement.spacedBy(8.dp),
                ) {
                    OutlinedButton(
                        onClick = {
                            val intent = Intent(Intent.ACTION_VIEW, Uri.parse("https://wa.me/918825425541")).apply {
                                flags = Intent.FLAG_ACTIVITY_NEW_TASK
                            }
                            try { context.startActivity(intent) } catch (_: Exception) {}
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(6.dp),
                    ) {
                        Text(text = "Contact Support", fontSize = 11.sp)
                    }

                    OutlinedButton(
                        onClick = {
                            Toast.makeText(context, "BALAMURUGAN JEWEL MANUFACTURERS • Coimbatore", Toast.LENGTH_LONG).show()
                        },
                        modifier = Modifier.weight(1f),
                        shape = RoundedCornerShape(6.dp),
                    ) {
                        Text(text = "About Us", fontSize = 11.sp)
                    }
                }
            }
        }
    }

    // Update Dialog
    if (showUpdateDialog && updateManifest != null) {
        val manifest = updateManifest!!
        val sizeMb = if (manifest.apkSizeBytes > 0) String.format("%.1f MB", manifest.apkSizeBytes / (1024.0 * 1024.0)) else ""

        AlertDialog(
            onDismissRequest = { showUpdateDialog = false },
            title = {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.SystemUpdate,
                        contentDescription = "Update",
                        tint = MetallicGold,
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = "Update Available",
                        fontWeight = FontWeight.Bold,
                        fontSize = 16.sp,
                        color = PrimaryContainerNavy,
                    )
                }
            },
            text = {
                Column {
                    Text(
                        text = "Version ${manifest.latestVersionName} ${if (sizeMb.isNotEmpty()) "($sizeMb)" else ""}",
                        fontWeight = FontWeight.SemiBold,
                        fontSize = 13.sp,
                        color = PrimaryContainerNavy,
                    )
                    Spacer(modifier = Modifier.height(8.dp))
                    Text(
                        text = "What's New:",
                        fontSize = 11.sp,
                        fontWeight = FontWeight.Bold,
                        color = TextSecondarySlate,
                    )
                    Text(
                        text = manifest.releaseNotes.ifBlank { "Performance improvements and bug fixes." },
                        fontSize = 12.sp,
                        color = TextOnSurface,
                        modifier = Modifier.padding(top = 2.dp, bottom = 8.dp),
                    )
                    Text(
                        text = "Official Release • BALAMURUGAN JEWEL MANUFACTURERS",
                        fontSize = 9.sp,
                        color = TextSecondarySlate,
                    )
                }
            },
            confirmButton = {
                Button(
                    onClick = {
                        showUpdateDialog = false
                        val url = manifest.downloadUrl.ifBlank { "http://10.0.2.2:8000/download" }
                        val intent = Intent(Intent.ACTION_VIEW, Uri.parse(url)).apply {
                            flags = Intent.FLAG_ACTIVITY_NEW_TASK
                        }
                        try {
                            context.startActivity(intent)
                        } catch (e: Exception) {
                            Toast.makeText(context, "Could not open browser for download", Toast.LENGTH_SHORT).show()
                        }
                    },
                    colors = ButtonDefaults.buttonColors(containerColor = MetallicGold),
                ) {
                    Text("Download & Install", color = PrimaryContainerNavy, fontWeight = FontWeight.Bold)
                }
            },
            dismissButton = {
                TextButton(onClick = { showUpdateDialog = false }) {
                    Text("Later", color = TextSecondarySlate)
                }
            },
        )
    }
}

@Composable
fun SettingToggleRow(
    title: String,
    subtitle: String,
    isChecked: Boolean,
    onCheckedChange: (Boolean) -> Unit,
) {
    Row(
        modifier = Modifier
            .fillMaxWidth()
            .padding(horizontal = 14.dp, vertical = 6.dp),
        horizontalArrangement = Arrangement.SpaceBetween,
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(modifier = Modifier.weight(1f)) {
            Text(
                text = title,
                fontSize = 13.sp,
                fontWeight = FontWeight.SemiBold,
                color = PrimaryContainerNavy,
            )
            Text(
                text = subtitle,
                fontSize = 11.sp,
                color = TextSecondarySlate,
            )
        }
        Switch(
            checked = isChecked,
            onCheckedChange = onCheckedChange,
            colors = SwitchDefaults.colors(
                checkedThumbColor = PrimaryContainerNavy,
                checkedTrackColor = SecondaryContainerGold,
                uncheckedThumbColor = TextSecondarySlate,
                uncheckedTrackColor = SurfaceContainerLow,
            ),
        )
    }
}
