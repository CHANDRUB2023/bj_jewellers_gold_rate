package com.bjjewelllers.goldrate.ui.screens.activation

import android.content.Intent
import android.net.Uri
import android.widget.Toast
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.Image
import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.wrapContentWidth
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.text.KeyboardActions
import androidx.compose.foundation.text.KeyboardOptions
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Calculate
import androidx.compose.material.icons.filled.ContentCopy
import androidx.compose.material.icons.filled.Key
import androidx.compose.material.icons.filled.Phone
import androidx.compose.material3.Button
import androidx.compose.material3.ButtonDefaults
import androidx.compose.material3.Card
import androidx.compose.material3.CardDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.OutlinedButton
import androidx.compose.material3.OutlinedTextField
import androidx.compose.material3.OutlinedTextFieldDefaults
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalClipboardManager
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.LocalSoftwareKeyboardController
import androidx.compose.ui.res.painterResource
import androidx.compose.ui.text.AnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardCapitalization
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import com.bjjewelllers.goldrate.R
import com.bjjewelllers.goldrate.data.local.DeviceAuthManager
import com.bjjewelllers.goldrate.data.remote.ActivateDeviceRequestDto
import com.bjjewelllers.goldrate.data.remote.NetworkClient
import com.bjjewelllers.goldrate.ui.theme.BullionGreen
import com.bjjewelllers.goldrate.ui.theme.CardBorderStroke
import com.bjjewelllers.goldrate.ui.theme.MarketRed
import com.bjjewelllers.goldrate.ui.theme.MetallicGold
import com.bjjewelllers.goldrate.ui.theme.PrimaryContainerNavy
import com.bjjewelllers.goldrate.ui.theme.ScaffoldBg
import com.bjjewelllers.goldrate.ui.theme.SecondaryContainerGold
import com.bjjewelllers.goldrate.ui.theme.SurfaceLowest
import com.bjjewelllers.goldrate.ui.theme.TextOnSurface
import com.bjjewelllers.goldrate.ui.theme.TextSecondarySlate
import kotlinx.coroutines.launch

@Composable
fun DeviceActivationScreen(
    onActivationSuccess: () -> Unit,
    onOpenCalculator: () -> Unit,
) {
    val context = LocalContext.current
    val clipboardManager = LocalClipboardManager.current
    val keyboardController = LocalSoftwareKeyboardController.current
    val scope = rememberCoroutineScope()

    val deviceId = remember { DeviceAuthManager.getDeviceId(context) }
    var codeInput by remember { mutableStateOf("") }
    var isLoading by remember { mutableStateOf(false) }
    var errorMessage by remember { mutableStateOf<String?>(null) }

    fun doActivate() {
        val code = codeInput.trim().uppercase()
        if (code.isBlank() || code.length < 6) {
            errorMessage = "Please enter a valid activation code (e.g. BJ-XXXX-XXXX)"
            return
        }

        isLoading = true
        errorMessage = null
        keyboardController?.hide()

        scope.launch {
            try {
                val pubKey = com.bjjewelllers.goldrate.data.local.DeviceKeyManager.getOrCreateDeviceKeyPair()
                val ts = System.currentTimeMillis() / 1000
                val popSig = if (pubKey.isNotBlank()) {
                    com.bjjewelllers.goldrate.data.local.DeviceKeyManager.signChallenge("$deviceId:$code:$ts")
                } else null

                val req = ActivateDeviceRequestDto(
                    deviceId = deviceId,
                    activationCode = code,
                    publicKey = pubKey.ifBlank { null },
                    popSignature = popSig,
                    timestamp = ts,
                    appVersion = "1.0.0",
                    androidVersion = android.os.Build.VERSION.RELEASE,
                )
                val resp = NetworkClient.apiService.activateDevice(req)
                val body = resp.body()
                val status = body?.status
                if (resp.isSuccessful && (status == "ACTIVE" || status == "success")) {
                    DeviceAuthManager.saveActivation(
                        context = context,
                        accessToken = body.accessToken ?: "",
                        refreshToken = body.refreshToken ?: "",
                        status = "ACTIVE",
                    )
                    Toast.makeText(context, "Device activated successfully!", Toast.LENGTH_SHORT).show()
                    onActivationSuccess()
                } else {
                    val errBody = resp.errorBody()?.string() ?: ""
                    errorMessage = if (errBody.contains("expired", ignoreCase = true)) {
                        "This activation code has expired. Please request a new code from administration."
                    } else if (errBody.contains("already", ignoreCase = true)) {
                        "This activation code has already been redeemed."
                    } else {
                        "Invalid activation code. Please check and try again."
                    }
                }
            } catch (e: Exception) {
                errorMessage = "Connection error. Ensure your device is online and retry."
            } finally {
                isLoading = false
            }
        }
    }

    Box(
        modifier = Modifier
            .fillMaxSize()
            .background(ScaffoldBg),
        contentAlignment = Alignment.Center,
    ) {
        Column(
            modifier = Modifier
                .fillMaxSize()
                .wrapContentWidth(Alignment.CenterHorizontally)
                .widthIn(max = 480.dp)
                .imePadding()
                .verticalScroll(rememberScrollState())
                .padding(24.dp),
            horizontalAlignment = Alignment.CenterHorizontally,
            verticalArrangement = Arrangement.Center,
        ) {
        Spacer(modifier = Modifier.height(20.dp))

        // Monogram Brand Logo
        Image(
            painter = painterResource(id = R.drawable.ic_bj_monogram),
            contentDescription = "BJ Jewellers Logo",
            modifier = Modifier
                .size(72.dp)
                .clip(RoundedCornerShape(14.dp)),
        )

        Spacer(modifier = Modifier.height(14.dp))

        Text(
            text = "BJ JEWELLERS",
            color = SecondaryContainerGold,
            fontSize = 22.sp,
            fontWeight = FontWeight.ExtraBold,
            letterSpacing = 1.5.sp,
        )

        Text(
            text = "Gold Ornaments Manufacturers, Coimbatore",
            color = TextSecondarySlate,
            fontSize = 12.sp,
            textAlign = TextAlign.Center,
            modifier = Modifier.padding(top = 2.dp),
        )

        Spacer(modifier = Modifier.height(24.dp))

        // Activation Card
        Card(
            modifier = Modifier.fillMaxWidth(),
            shape = RoundedCornerShape(16.dp),
            colors = CardDefaults.cardColors(containerColor = SurfaceLowest),
            border = BorderStroke(1.2.dp, MetallicGold.copy(alpha = 0.5f)),
        ) {
            Column(
                modifier = Modifier.padding(20.dp),
                horizontalAlignment = Alignment.CenterHorizontally,
            ) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Icon(
                        imageVector = Icons.Default.Key,
                        contentDescription = "Key",
                        tint = MetallicGold,
                        modifier = Modifier.size(20.dp),
                    )
                    Spacer(modifier = Modifier.width(8.dp))
                    Text(
                        text = "ONE-TIME DEVICE ACTIVATION",
                        color = PrimaryContainerNavy,
                        fontWeight = FontWeight.Bold,
                        fontSize = 13.sp,
                        letterSpacing = 0.5.sp,
                    )
                }

                Text(
                    text = "This application is restricted to authorized partners, artisans, and clients. Enter your single-use code to activate.",
                    fontSize = 12.sp,
                    color = TextSecondarySlate,
                    textAlign = TextAlign.Center,
                    modifier = Modifier.padding(top = 8.dp, bottom = 16.dp),
                )

                // Device ID Display
                Card(
                    modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(8.dp),
                    colors = CardDefaults.cardColors(containerColor = ScaffoldBg),
                    border = BorderStroke(1.dp, CardBorderStroke),
                ) {
                    Row(
                        modifier = Modifier
                            .fillMaxWidth()
                            .padding(horizontal = 12.dp, vertical = 8.dp),
                        horizontalArrangement = Arrangement.SpaceBetween,
                        verticalAlignment = Alignment.CenterVertically,
                    ) {
                        Column {
                            Text(
                                text = "YOUR DEVICE INSTALLATION ID",
                                fontSize = 9.sp,
                                fontWeight = FontWeight.Bold,
                                color = TextSecondarySlate,
                            )
                            Text(
                                text = deviceId,
                                fontSize = 12.sp,
                                fontWeight = FontWeight.Bold,
                                color = PrimaryContainerNavy,
                            )
                        }
                        IconButton(
                            onClick = {
                                clipboardManager.setText(AnnotatedString(deviceId))
                                Toast.makeText(context, "Copied Device ID to clipboard", Toast.LENGTH_SHORT).show()
                            },
                            modifier = Modifier.size(32.dp),
                        ) {
                            Icon(
                                imageVector = Icons.Default.ContentCopy,
                                contentDescription = "Copy",
                                tint = MetallicGold,
                                modifier = Modifier.size(16.dp),
                            )
                        }
                    }
                }

                Spacer(modifier = Modifier.height(16.dp))

                // Activation Code Input
                OutlinedTextField(
                    value = codeInput,
                    onValueChange = {
                        codeInput = it.uppercase()
                        if (errorMessage != null) errorMessage = null
                    },
                    label = { Text("Activation Code (e.g. BJ-XXXX-XXXX)") },
                    singleLine = true,
                    enabled = !isLoading,
                    keyboardOptions = KeyboardOptions(
                        capitalization = KeyboardCapitalization.Characters,
                        imeAction = ImeAction.Done,
                    ),
                    keyboardActions = KeyboardActions(
                        onDone = { doActivate() },
                    ),
                    modifier = Modifier.fillMaxWidth(),
                    colors = OutlinedTextFieldDefaults.colors(
                        focusedBorderColor = MetallicGold,
                        unfocusedBorderColor = CardBorderStroke,
                        focusedLabelColor = MetallicGold,
                    ),
                    shape = RoundedCornerShape(8.dp),
                )

                // Error message
                if (errorMessage != null) {
                    Text(
                        text = errorMessage!!,
                        color = MarketRed,
                        fontSize = 11.sp,
                        textAlign = TextAlign.Center,
                        modifier = Modifier.padding(top = 8.dp),
                    )
                }

                Spacer(modifier = Modifier.height(20.dp))

                // Submit Button
                Button(
                    onClick = { doActivate() },
                    enabled = !isLoading,
                    colors = ButtonDefaults.buttonColors(containerColor = MetallicGold),
                    shape = RoundedCornerShape(8.dp),
                    modifier = Modifier
                        .fillMaxWidth()
                        .height(48.dp),
                ) {
                    if (isLoading) {
                        CircularProgressIndicator(
                            color = PrimaryContainerNavy,
                            modifier = Modifier.size(20.dp),
                            strokeWidth = 2.dp,
                        )
                    } else {
                        Text(
                            text = "Activate Device",
                            color = PrimaryContainerNavy,
                            fontWeight = FontWeight.Bold,
                            fontSize = 14.sp,
                        )
                    }
                }
            }
        }

        Spacer(modifier = Modifier.height(20.dp))

        // Offline Calculator Option
        OutlinedButton(
            onClick = onOpenCalculator,
            shape = RoundedCornerShape(8.dp),
            border = BorderStroke(1.dp, CardBorderStroke),
            colors = ButtonDefaults.outlinedButtonColors(contentColor = TextOnSurface),
            modifier = Modifier.fillMaxWidth(),
        ) {
            Icon(
                imageVector = Icons.Default.Calculate,
                contentDescription = "Calculator",
                tint = SecondaryContainerGold,
                modifier = Modifier.size(18.dp),
            )
            Spacer(modifier = Modifier.width(8.dp))
            Text(
                text = "Use Standard Calculator (Offline)",
                fontSize = 12.sp,
                fontWeight = FontWeight.Medium,
            )
        }

        Spacer(modifier = Modifier.height(16.dp))

        // Contact Admin Help
        Row(
            modifier = Modifier.padding(top = 8.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Icon(
                imageVector = Icons.Default.Phone,
                contentDescription = "Help",
                tint = BullionGreen,
                modifier = Modifier.size(14.dp),
            )
            Spacer(modifier = Modifier.width(6.dp))
            Text(
                text = "Need an activation code? Call +91 88254 25541",
                fontSize = 11.sp,
                color = TextSecondarySlate,
            )
        }

        Spacer(modifier = Modifier.height(24.dp))
    }
}
}
