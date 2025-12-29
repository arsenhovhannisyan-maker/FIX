import quickfix as fix
import threading
import time
import logging

latest_fix_date = None
date_lock = threading.Lock()
_initiator = None

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def get_latest_fix_date():
    with date_lock:
        return latest_fix_date

class SimpleFixApp(fix.Application):
    def onCreate(self, sessionID):
        logger.info(f"✓ Создана FIX сессия: {sessionID}")

    def onLogon(self, sessionID):
        logger.info(f"✅ УСПЕШНЫЙ LOGON! Соединение установлено с сервером")

    def onLogout(self, sessionID):
        logger.info(f"⚠️  Logout от сессии: {sessionID}")

    def toAdmin(self, message, sessionID):
        msg_type = fix.MsgType()
        message.getHeader().getField(msg_type)
        logger.info(f"🔼 Отправляю Admin: {msg_type.getValue()}")

        if msg_type.getValue() == fix.MsgType_Logon:
            message.setField(fix.Password("Df2Hy8nM"))
            logger.info(f"Добавлен пароль в Logon")

    def fromAdmin(self, message, sessionID):
        msg_type = fix.MsgType()
        message.getHeader().getField(msg_type)
        logger.info(f"🔽 Получен Admin ответ: {msg_type.getValue()}")

    def toApp(self, message, sessionID):
        pass

    def fromApp(self, message, sessionID):
        msg_type = fix.MsgType()
        message.getHeader().getField(msg_type)
        logger.info(f"📨 Получено бизнес-сообщение: {msg_type.getValue()}")

        logger.info(f"Полное сообщение: {message.toString()}")

        global latest_fix_date
        try:
            if message.isSetField(52):
                sending_time_field = fix.SendingTime()
                message.getField(sending_time_field)
                date_str = sending_time_field.getString()
                logger.info(f"SendingTime получен: {date_str}")
                if len(date_str) >= 8:
                    with date_lock:
                        latest_fix_date = date_str[:8]
                        logger.info(f"Дата обновлена: {latest_fix_date}")

            elif message.isSetField(60):
                transact_time_field = fix.TransactTime()
                message.getField(transact_time_field)
                date_str = transact_time_field.getString()
                logger.info(f"TransactTime получен: {date_str}")
                if len(date_str) >= 8:
                    with date_lock:
                        latest_fix_date = date_str[:8]
                        logger.info(f"Дата обновлена: {latest_fix_date}")

        except Exception as e:
            logger.error(f"Ошибка обработки даты: {e}")

def start_fix():
    global _initiator
    try:
        logger.info("🚀 Запуск FIX-клиента...")
        settings = fix.SessionSettings("config.cfg")
        application = SimpleFixApp()
        store_factory = fix.FileStoreFactory(settings)
        log_factory = fix.FileLogFactory(settings)

        _initiator = fix.SocketInitiator(application, store_factory, settings, log_factory)
        _initiator.start()
        logger.info("✅ FIX-клиент запущен и пытается подключиться...")

        while True:
            time.sleep(1)

    except Exception as e:
        logger.error(f"❌ КРИТИЧЕСКАЯ ОШИБКА при запуске FIX: {e}")
        import traceback
        logger.error(traceback.format_exc())