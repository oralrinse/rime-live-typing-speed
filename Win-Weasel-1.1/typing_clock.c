#include <windows.h>
#include <stdint.h>

typedef struct lua_State lua_State;
typedef void (*lua_push_integer)(lua_State *, int64_t);

/* Build an x64 Lua module with gcc -shared -O2 -o typing_clock.dll typing_clock.c. */
__declspec(dllexport) int typing_now_ms(lua_State *state)
{
    HMODULE rime = GetModuleHandleW(L"rime.dll");
    if (!rime) {
        return 0;
    }
    lua_push_integer push = (lua_push_integer)GetProcAddress(rime, "lua_pushinteger");
    if (!push) {
        return 0;
    }

    FILETIME time;
    GetSystemTimePreciseAsFileTime(&time);
    uint64_t ticks = ((uint64_t)time.dwHighDateTime << 32) | time.dwLowDateTime;
    push(state, (ticks - UINT64_C(116444736000000000)) / 10000);
    return 1;
}
