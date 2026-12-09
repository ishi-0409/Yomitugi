// API の基点URL（未設定ならデプロイ済みの API Gateway を使う）。検索と本1冊の取得で共通に使う
export const API_BASE_URL = import.meta.env.VITE_API_URL || 'https://9lkbaom8zg.execute-api.ap-northeast-1.amazonaws.com'
