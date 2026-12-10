# Dùng PyMySQL thay cho mysqlclient để cài đặt dễ trên Windows/macOS/Linux.
import pymysql

pymysql.version_info = (2, 2, 1, "final", 0)  # Django kiểm tra phiên bản mysqlclient
pymysql.install_as_MySQLdb()
