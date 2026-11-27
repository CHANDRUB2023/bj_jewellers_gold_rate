package com.bjjewelllers.goldrate.data.local

import android.content.Context
import android.content.SharedPreferences
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import java.util.UUID

object DeviceAuthManager {
    private const val PREFS_NAME = "bj_device_auth_prefs"
    private const val KEY_DEVICE_ID = "key_device_id"
    private const val KEY_ACCESS_TOKEN = "key_access_token"
    private const val KEY_REFRESH_TOKEN = "key_refresh_token"
    private const val KEY_STATUS = "key_status"
    private const val KEY_ACTIVATED_AT = "key_activated_at"

    private val _activationStateFlow = MutableStateFlow(false)
    val activationStateFlow: StateFlow<Boolean> = _activationStateFlow.asStateFlow()

    private val _isRevokedFlow = MutableStateFlow(false)
    val isRevokedFlow: StateFlow<Boolean> = _isRevokedFlow.asStateFlow()

    private fun getPrefs(context: Context): SharedPreferences {
        return context.getSharedPreferences(PREFS_NAME, Context.MODE_PRIVATE)
    }

    fun init(context: Context) {
        val prefs = getPrefs(context)
        val token = prefs.getString(KEY_ACCESS_TOKEN, null)
        val status = prefs.getString(KEY_STATUS, null)
        _activationStateFlow.value = (!token.isNullOrBlank() && status == "ACTIVE")
        _isRevokedFlow.value = (status == "REVOKED")
    }

    fun getDeviceId(context: Context): String {
        val prefs = getPrefs(context)
        var id = prefs.getString(KEY_DEVICE_ID, null)
        if (id.isNullOrBlank()) {
            id = "BJ-DEV-" + UUID.randomUUID().toString().replace("-", "").take(12).uppercase()
            prefs.edit().putString(KEY_DEVICE_ID, id).apply()
        }
        return id
    }

    fun isActivated(context: Context): Boolean {
        val prefs = getPrefs(context)
        val token = prefs.getString(KEY_ACCESS_TOKEN, null)
        val status = prefs.getString(KEY_STATUS, null)
        val activated = (!token.isNullOrBlank() && status == "ACTIVE")
        _activationStateFlow.value = activated
        return activated
    }

    fun getAccessToken(context: Context): String? {
        return getPrefs(context).getString(KEY_ACCESS_TOKEN, null)
    }

    fun getRefreshToken(context: Context): String? {
        return getPrefs(context).getString(KEY_REFRESH_TOKEN, null)
    }

    fun getStatus(context: Context): String {
        return getPrefs(context).getString(KEY_STATUS, "NOT_ACTIVATED") ?: "NOT_ACTIVATED"
    }

    fun saveActivation(context: Context, accessToken: String, refreshToken: String, status: String = "ACTIVE") {
        getPrefs(context).edit()
            .putString(KEY_ACCESS_TOKEN, accessToken)
            .putString(KEY_REFRESH_TOKEN, refreshToken)
            .putString(KEY_STATUS, status)
            .putString(KEY_ACTIVATED_AT, System.currentTimeMillis().toString())
            .apply()

        _activationStateFlow.value = (status == "ACTIVE")
        _isRevokedFlow.value = (status == "REVOKED")
    }

    fun markRevoked(context: Context) {
        getPrefs(context).edit()
            .putString(KEY_STATUS, "REVOKED")
            .remove(KEY_ACCESS_TOKEN)
            .apply()

        _activationStateFlow.value = false
        _isRevokedFlow.value = true
    }

    fun clearActivation(context: Context) {
        getPrefs(context).edit().clear().apply()
        _activationStateFlow.value = false
        _isRevokedFlow.value = false
    }
}
