import json

workflow = {
  "name": "Medical AI & CreditGuard Bot",
  "nodes": [
    {
      "parameters": {
        "updates": [
          "message"
        ]
      },
      "id": "2",
      "name": "Telegram Trigger (Message)",
      "type": "n8n-nodes-base.telegramTrigger",
      "typeVersion": 1,
      "position": [
        220,
        280
      ],
      "webhookId": "bot-webhook-1"
    },
    {
      "parameters": {
        "chatId": "={{$json.message.chat.id}}",
        "text": "Bienvenido al asistente de IA. Selecciona qué acción deseas realizar:",
        "replyMarkup": "inlineKeyboard",
        "inlineKeyboard": {
          "rows": [
            {
              "row": {
                "buttons": [
                  {
                    "text": "💰 CreditGuard",
                    "callback_data": "creditguard"
                  },
                  {
                    "text": "🏥 Examen Médico",
                    "callback_data": "medical"
                  }
                ]
              }
            }
          ]
        }
      },
      "id": "3",
      "name": "Send Menu",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.1,
      "position": [
        640,
        180
      ]
    },
    {
      "parameters": {
        "conditions": {
          "string": [
            {
              "value1": "={{$json.message.text}}",
              "value2": "/start"
            }
          ]
        }
      },
      "id": "4",
      "name": "Is /start?",
      "type": "n8n-nodes-base.if",
      "typeVersion": 1,
      "position": [
        420,
        280
      ]
    },
    {
      "parameters": {
        "updates": [
          "callback_query"
        ]
      },
      "id": "5",
      "name": "Telegram Trigger (Callback)",
      "type": "n8n-nodes-base.telegramTrigger",
      "typeVersion": 1,
      "position": [
        220,
        500
      ],
      "webhookId": "bot-webhook-2"
    },
    {
      "parameters": {
        "dataType": "string",
        "value1": "={{$json.callback_query.data}}",
        "rules": {
          "rules": [
            {
              "value2": "creditguard"
            },
            {
              "value2": "medical",
              "output": 1
            }
          ]
        }
      },
      "id": "6",
      "name": "Switch Callback",
      "type": "n8n-nodes-base.switch",
      "typeVersion": 1,
      "position": [
        420,
        500
      ]
    },
    {
      "parameters": {
        "jsCode": "const rand = (min, max) => Math.floor(Math.random() * (max - min + 1)) + min;\n\nreturn {\n  LIMIT_BAL: rand(10000, 500000),\n  SEX: rand(1, 2),\n  EDUCATION: rand(1, 4),\n  MARRIAGE: rand(1, 3),\n  AGE: rand(21, 65),\n  PAY_0: rand(-1, 2),\n  PAY_2: rand(-1, 2),\n  PAY_3: rand(-1, 2),\n  PAY_4: rand(-1, 2),\n  PAY_5: rand(-1, 2),\n  PAY_6: rand(-1, 2),\n  BILL_AMT1: rand(0, 80000),\n  BILL_AMT2: rand(0, 80000),\n  BILL_AMT3: rand(0, 80000),\n  BILL_AMT4: rand(0, 80000),\n  BILL_AMT5: rand(0, 80000),\n  BILL_AMT6: rand(0, 80000),\n  PAY_AMT1: rand(0, 15000),\n  PAY_AMT2: rand(0, 15000),\n  PAY_AMT3: rand(0, 15000),\n  PAY_AMT4: rand(0, 15000),\n  PAY_AMT5: rand(0, 15000),\n  PAY_AMT6: rand(0, 15000)\n};"
      },
      "id": "7",
      "name": "Generate Credit Data",
      "type": "n8n-nodes-base.code",
      "typeVersion": 1,
      "position": [
        640,
        420
      ]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "http://localhost:8000/predict",
        "sendBody": true,
        "bodyParameters": {
          "parameters": [
            { "name": "LIMIT_BAL", "value": "={{$json.LIMIT_BAL}}" },
            { "name": "SEX", "value": "={{$json.SEX}}" },
            { "name": "EDUCATION", "value": "={{$json.EDUCATION}}" },
            { "name": "MARRIAGE", "value": "={{$json.MARRIAGE}}" },
            { "name": "AGE", "value": "={{$json.AGE}}" },
            { "name": "PAY_0", "value": "={{$json.PAY_0}}" },
            { "name": "PAY_2", "value": "={{$json.PAY_2}}" },
            { "name": "PAY_3", "value": "={{$json.PAY_3}}" },
            { "name": "PAY_4", "value": "={{$json.PAY_4}}" },
            { "name": "PAY_5", "value": "={{$json.PAY_5}}" },
            { "name": "PAY_6", "value": "={{$json.PAY_6}}" },
            { "name": "BILL_AMT1", "value": "={{$json.BILL_AMT1}}" },
            { "name": "BILL_AMT2", "value": "={{$json.BILL_AMT2}}" },
            { "name": "BILL_AMT3", "value": "={{$json.BILL_AMT3}}" },
            { "name": "BILL_AMT4", "value": "={{$json.BILL_AMT4}}" },
            { "name": "BILL_AMT5", "value": "={{$json.BILL_AMT5}}" },
            { "name": "BILL_AMT6", "value": "={{$json.BILL_AMT6}}" },
            { "name": "PAY_AMT1", "value": "={{$json.PAY_AMT1}}" },
            { "name": "PAY_AMT2", "value": "={{$json.PAY_AMT2}}" },
            { "name": "PAY_AMT3", "value": "={{$json.PAY_AMT3}}" },
            { "name": "PAY_AMT4", "value": "={{$json.PAY_AMT4}}" },
            { "name": "PAY_AMT5", "value": "={{$json.PAY_AMT5}}" },
            { "name": "PAY_AMT6", "value": "={{$json.PAY_AMT6}}" }
          ]
        },
        "options": {}
      },
      "id": "8",
      "name": "Call CreditGuard API",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 3,
      "position": [
        860,
        420
      ]
    },
    {
      "parameters": {
        "chatId": "={{$('Telegram Trigger (Callback)').item.json.callback_query.message.chat.id}}",
        "text": "=Resultado de CreditGuard:\n\nProbabilidad de Default: {{($json.probability * 100).toFixed(2)}}%\n\n{{ $json.default_prediction === 1 ? '⚠️ CRÉDITO DENEGADO. ' + ($json.reason || 'Alto riesgo de incumplimiento.') : '✅ CRÉDITO APROBADO. Bajo riesgo.' }}",
        "additionalFields": {}
      },
      "id": "9",
      "name": "Send Credit Result",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.1,
      "position": [
        1080,
        420
      ]
    },
    {
      "parameters": {
        "chatId": "={{$('Telegram Trigger (Callback)').item.json.callback_query.message.chat.id}}",
        "text": "Por favor, envía una foto de tu estudio. En la descripción (caption) de la foto escribe la palabra 'emocion' o 'tumor' para saber qué modelo de IA aplicar.",
        "additionalFields": {}
      },
      "id": "10",
      "name": "Prompt Medical Image",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.1,
      "position": [
        640,
        600
      ]
    },
    {
      "parameters": {
        "conditions": {
          "boolean": [
            {
              "value1": "={{$json.message.photo ? true : false}}",
              "value2": true
            }
          ]
        }
      },
      "id": "11",
      "name": "Has Photo?",
      "type": "n8n-nodes-base.if",
      "typeVersion": 1,
      "position": [
        640,
        800
      ]
    },
    {
      "parameters": {
        "operation": "get",
        "fileId": "={{$json.message.photo.pop().file_id}}"
      },
      "id": "12",
      "name": "Download File",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.1,
      "position": [
        860,
        800
      ]
    },
    {
      "parameters": {
        "jsCode": "const caption = ($('Telegram Trigger (Message)').item.json.message.caption || '').toLowerCase();\nlet url = '';\nif (caption.includes('emocion') || caption.includes('emoción')) {\n  url = 'http://localhost:8080/api/predict/emotion';\n} else if (caption.includes('tumor')) {\n  url = 'http://localhost:8080/api/predict/tumor';\n} else {\n  throw new Error('No se especificó emocion o tumor en la descripción de la foto.');\n}\n\nreturn {\n  url: url\n};"
      },
      "id": "13",
      "name": "Determine API URL",
      "type": "n8n-nodes-base.code",
      "typeVersion": 1,
      "position": [
        1080,
        800
      ]
    },
    {
      "parameters": {
        "method": "POST",
        "url": "={{$json.url}}",
        "sendBody": true,
        "contentType": "multipart-form-data",
        "bodyParameters": {
          "parameters": [
            {
              "parameterType": "formBinaryData",
              "name": "image",
              "inputDataFieldName": "data"
            }
          ]
        },
        "options": {}
      },
      "id": "14",
      "name": "Call Medical API",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 3,
      "position": [
        1300,
        800
      ]
    },
    {
      "parameters": {
        "url": "={{$json.processed_url}}",
        "responseFormat": "file",
        "options": {}
      },
      "id": "15",
      "name": "Download Result Image",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 3,
      "position": [
        1520,
        800
      ]
    },
    {
      "parameters": {
        "operation": "sendPhoto",
        "chatId": "={{$('Telegram Trigger (Message)').item.json.message.chat.id}}",
        "file": "data",
        "additionalFields": {
          "caption": "=Predicción: {{$('Call Medical API').item.json.label}}\nMódulo: {{$('Call Medical API').item.json.type}}"
        }
      },
      "id": "16",
      "name": "Send Medical Result",
      "type": "n8n-nodes-base.telegram",
      "typeVersion": 1.1,
      "position": [
        1740,
        800
      ]
    }
  ],
  "connections": {
    "Telegram Trigger (Message)": {
      "main": [
        [
          {
            "node": "Is /start?",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Is /start?": {
      "main": [
        [
          {
            "node": "Send Menu",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Has Photo?",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Telegram Trigger (Callback)": {
      "main": [
        [
          {
            "node": "Switch Callback",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Switch Callback": {
      "main": [
        [
          {
            "node": "Generate Credit Data",
            "type": "main",
            "index": 0
          }
        ],
        [
          {
            "node": "Prompt Medical Image",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Generate Credit Data": {
      "main": [
        [
          {
            "node": "Call CreditGuard API",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Call CreditGuard API": {
      "main": [
        [
          {
            "node": "Send Credit Result",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Has Photo?": {
      "main": [
        [
          {
            "node": "Download File",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Download File": {
      "main": [
        [
          {
            "node": "Determine API URL",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Determine API URL": {
      "main": [
        [
          {
            "node": "Call Medical API",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Call Medical API": {
      "main": [
        [
          {
            "node": "Download Result Image",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Download Result Image": {
      "main": [
        [
          {
            "node": "Send Medical Result",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  }
}

with open('/home/milkina/IA/telegram_bot_workflow.json', 'w') as f:
    json.dump(workflow, f, indent=2)
