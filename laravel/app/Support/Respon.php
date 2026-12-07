<?php

namespace App\Support;

use Illuminate\Http\JsonResponse;

/** Bentuk respons sama dengan versi Go: {success, status, message, data?}. */
class Respon
{
    private const FLAG = JSON_UNESCAPED_UNICODE | JSON_UNESCAPED_SLASHES | JSON_PRESERVE_ZERO_FRACTION;

    public static function ok(mixed $data = null): JsonResponse
    {
        $b = ['success' => true, 'status' => 200, 'message' => 'OK'];
        if ($data !== null) {
            $b['data'] = $data;
        }

        return response()->json($b, 200, [], self::FLAG);
    }

    public static function gagal(int $status, string $pesan): JsonResponse
    {
        return response()->json(['success' => false, 'status' => $status, 'message' => $pesan], $status, [], self::FLAG);
    }
}
