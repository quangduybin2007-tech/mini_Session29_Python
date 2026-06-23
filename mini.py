from abc import ABC, abstractmethod
import logging
import re

# Cấu hình logging doanh nghiệp
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger("SmartFactory")

# --- ĐỊNH NGHĨA CÁC LỚP THIẾT BỊ ---

class BaseDevice(ABC):
    factory_name = "Rikkei Smart Factory"
    base_maintenance_cost = 1000000

    def __init__(self, device_code: str, device_name: str):
        if not self.validate_device_code(device_code):
            raise ValueError("ERR-IOT-01")
        self.device_code = device_code
        self._device_name = ""
        self.device_name = device_name  # Gọi qua setter để chuẩn hóa
        self.__operating_hours = 0.0    # Thuộc tính private

    @property
    def device_name(self):
        return self._device_name

    @device_name.setter
    def device_name(self, value: str):
        # Tự động chuẩn hóa: In hoa, xóa khoảng trắng thừa
        self._device_name = " ".join(value.strip().upper().split())

    @property
    def operating_hours(self):
        return self.__operating_hours

    def add_operating_hours(self, hours: float):
        if hours <= 0:
            raise ValueError("ERR-IOT-03")
        self.__operating_hours += hours

    @abstractmethod
    def track_performance(self):
        pass

    @abstractmethod
    def run_diagnostic(self):
        pass

    @staticmethod
    def validate_device_code(device_code: str) -> bool:
        # Kiểm tra mã 10 ký tự và bắt đầu bằng chữ
        return bool(re.match(r'^[A-Za-z].{9}$', device_code)) and len(device_code) == 10

    @classmethod
    def update_maintenance_cost(cls, new_cost: float):
        cls.base_maintenance_cost = new_cost

    # Nạp chồng toán tử cộng (+)
    def __add__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("ERR-IOT-04")
        return self.operating_hours + other.operating_hours

    # Nạp chồng toán tử so sánh nhỏ hơn (<)
    def __lt__(self, other):
        if not isinstance(other, BaseDevice):
            raise TypeError("ERR-IOT-04")
        return self.operating_hours < other.operating_hours


class ProductionRobot(BaseDevice):
    def __init__(self, device_code: str, device_name: str, completed_products: int = 0):
        super().__init__(device_code, device_name)
        self.completed_products = completed_products

    def track_performance(self):
        # Giả lập công thức tính OEE đơn giản dựa trên số giờ vận hành và sản lượng
        if self.operating_hours == 0:
            return 0.0
        # Ví dụ: Giả định năng suất tiêu chuẩn là 50 sản phẩm/giờ
        oee = (self.completed_products / (self.operating_hours * 50)) * 100
        return min(oee, 100.0)

    def run_diagnostic(self):
        print("--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
        if self.completed_products > 10000:
            print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
            print(f"Kết quả chẩn đoán: Bảo trì khẩn cấp! Sản lượng vượt ngưỡng ({self.completed_products:,} > 10,000 sản phẩm).")
        else:
            print("[Hệ thống ổn định]: Robot sản xuất hoạt động bình thường.")
        print(f"Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND")


class ThermalSensor(BaseDevice):
    def __init__(self, device_code: str, device_name: str, current_temperature: float = 35.0, safety_threshold: float = 80.0):
        super().__init__(device_code, device_name)
        self.current_temperature = current_temperature
        self.safety_threshold = safety_threshold

    def track_performance(self):
        # Tính biên độ nhiệt so với môi trường lý tưởng (25 độ C)
        return abs(self.current_temperature - 25.0)

    def run_diagnostic(self):
        print("--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
        if self.current_temperature > self.safety_threshold:
            print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
            print(f"Kết quả chẩn đoán: Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature}°C / Ngưỡng an toàn: {self.safety_threshold}°C)")
        else:
            print("[Hệ thống ổn định]: Nhiệt độ trong tầm kiểm soát.")
        print(f"Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND")


# Đa kế thừa tuân thủ MRO: HybridSmartActuator -> ProductionRobot -> ThermalSensor -> BaseDevice
class HybridSmartActuator(ProductionRobot, ThermalSensor):
    def __init__(self, device_code: str, device_name: str):
        # Khởi tạo chuỗi kế thừa theo đúng MRO
        super().__init__(device_code, device_name)
        ThermalSensor.__init__(self, device_code, device_name)

    def track_performance(self):
        # Hành vi đa hình kết hợp dữ liệu cả 2 lớp cha
        oee = ProductionRobot.track_performance(self)
        return oee # Trả về OEE làm chỉ số tổng thể chính

    def run_diagnostic(self):
        # Kiểm tra cả 2 điều kiện lỗi từ lớp cha
        print("--- QUY TRÌNH TỰ CHẨN ĐOÁN LỖI KỸ THUẬT ---")
        triggered = False
        if self.current_temperature > self.safety_threshold:
            print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
            print(f"Kết quả chẩn đoán: Nguy hiểm: Vượt ngưỡng nhiệt! (Nhiệt độ hiện tại: {self.current_temperature}°C / Ngưỡng an toàn: {self.safety_threshold}°C)")
            triggered = True
        elif self.completed_products > 10000:
            print("[Cảnh báo hệ thống]: Thiết bị phát hiện trạng thái bất thường!")
            print(f"Kết quả chẩn đoán: Vượt sản lượng định mức robot ({self.completed_products:,} sản phẩm).")
            triggered = True
        
        if not triggered:
            print("[Hệ thống ổn định]: Thiết bị lai hoạt động hoàn hảo.")
        print(f"Định mức chi phí bảo trì hệ thống dự kiến: {self.base_maintenance_cost:,} VND")


# --- CÁC CỔNG NGOẠI VI (DUCK TYPING) ---

class MQTTEngineGateway:
    def process_stream(self, device_code: str, payload: dict):
        print("[Hệ thống MQTT Engine]: Đang khởi tạo băng thông kết nối dữ liệu IoT...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Dữ liệu của thiết bị {device_code} đã được đóng gói và xuất chuỗi luồng thành công.")

class ERPReportGateway:
    def process_stream(self, device_code: str, payload: dict):
        print("[Hệ thống ERP Gateway]: Đang đồng bộ hóa dữ liệu tài nguyên doanh nghiệp...")
        print("Xác thực cổng ngoại vi bằng Duck Typing thành công!")
        print(f"Thiết bị {device_code} đã gửi báo cáo kiểm kê dữ liệu sản xuất lên hệ thống ERP.")

# Hàm toàn cục lỏng lẻo sử dụng cơ chế Duck Typing
def export_telemetry_data(data_gateway, device_object: BaseDevice):
    if not hasattr(data_gateway, 'process_stream'):
        raise AttributeError("ERR-IOT-05")
    
    # Đóng gói gói tin telemetry ngẫu nhiên
    payload = {
        "name": device_object.device_name,
        "hours": device_object.operating_hours
    }
    data_gateway.process_stream(device_object.device_code, payload)


# --- HỆ THỐNG MENU CLI & BẪY LỖI TRỰC QUAN ---

def print_error(err_code: str):
    error_map = {
        "ERR-IOT-01": "[Lỗi] (ERR-IOT-01): Mã thiết bị không hợp lệ! Phải gồm đúng 10 ký tự và bắt đầu bằng tiền tố quy định.",
        "ERR-IOT-02": "[Lỗi] (ERR-IOT-02): Thao tác bị từ chối! Hệ thống chưa có thông tin thiết bị hoạt động.",
        "ERR-IOT-03": "[Lỗi] (ERR-IOT-03): Định dạng dữ liệu sai! Giá trị nhập vào phải là số lớn hơn 0.",
        "ERR-IOT-04": "[Lỗi] (ERR-IOT-04): Lỗi kiểu dữ liệu! Không thể thực hiện toán tử với đối tượng ngoài hệ thống.",
        "ERR-IOT-05": "[Lỗi] (ERR-IOT-05): Xung đột kiến trúc! Không thể xuất dữ liệu do cấu hình cổng ngoại vi không tương thích.",
        "ERR-IOT-06": "[Lỗi] (ERR-IOT-06): Lựa chọn không hợp lệ! Vui lòng nhập đúng số thứ tự chức năng từ 1 đến 7."
    }
    print(error_map.get(err_code, f"[Lỗi Hệ thống Không xác định]: {err_code}"))


def main():
    devices_list = []
    current_device = None

    while True:
        print("\n=== RIKKEI SMART FACTORY IOT SIMULATOR ===")
        print("1. Đăng ký & Khởi tạo thiết bị IoT mới")
        print("2. Xem thông tin thiết bị & Thứ tự kế thừa (MRO)")
        print("3. Check-in giờ vận hành & Cập nhật chỉ số hiệu suất")
        print("4. Thực thi quy trình tự chẩn đoán kỹ thuật")
        print("5. Cộng gộp thời gian tải & So sánh hao mòn")
        print("6. Xuất dữ liệu vận hành ra Cổng ngoại vi")
        print("7. Thoát chương trình")
        
        choice = input("Chọn chức năng (1-7): ").strip()
        
        if choice == '1':
            print("--- ĐĂNG KÝ THIẾT BỊ IOT MỚI ---")
            print("1. Production Robot (Robot sản xuất lắp ráp)")
            print("2. Thermal Sensor (Cảm biến nhiệt độ)")
            print("3. Hybrid Smart Actuator (Thiết bị truyền động lai)")
            
            type_choice = input("Chọn phân loại thiết bị (1-3): ").strip()
            if type_choice not in ['1', '2', '3']:
                print_error("ERR-IOT-06")
                continue
                
            code = input("Nhập mã thiết bị 10 ký tự: ").strip()
            name = input("Nhập tên thiết bị: ")
            
            try:
                if type_choice == '1':
                    new_device = ProductionRobot(code, name)
                    msg = "Đăng ký Robot sản xuất thành công!"
                elif type_choice == '2':
                    new_device = ThermalSensor(code, name)
                    msg = "Đăng ký Cảm biến nhiệt độ thành công!"
                else:
                    new_device = HybridSmartActuator(code, name)
                    msg = "Đăng ký Thiết bị truyền động lai thành công!"
                
                devices_list.append(new_device)
                current_device = new_device
                print(f"[Thành công]: {msg}")
                print(f"Tên thiết bị: {current_device.device_name}")
                logger.info(f"Khởi tạo thành công thiết bị {code}")
            except ValueError as e:
                if str(e) == "ERR-IOT-01":
                    print_error("ERR-IOT-01")
                else:
                    print_error("ERR-IOT-03")

        elif choice in ['2', '3', '4', '5', '6']:
            # Kiểm tra bẫy thao tác rỗng (ERR-IOT-02)
            if current_device is None:
                print_error("ERR-IOT-02")
                continue
                
            if choice == '2':
                print("--- THÔNG TIN THIẾT BỊ HIỆN TẠI ---")
                print(f"Loại thiết bị: {type(current_device).__name__}")
                print(f"Nhà máy: {current_device.factory_name}")
                print(f"Mã thiết bị: {current_device.device_code}")
                print(f"Tên thiết bị: {current_device.device_name}")
                print(f"Số giờ vận hành: {current_device.operating_hours} giờ")
                
                if isinstance(current_device, ProductionRobot):
                    print(f"Sản phẩm hoàn thành: {current_device.completed_products} sản phẩm")
                if isinstance(current_device, ThermalSensor):
                    print(f"Nhiệt độ hiện tại: {current_device.current_temperature} độ C")
                
                # Hiển thị chuỗi thứ tự kế thừa MRO
                mro_chain = " -> ".join([cls.__name__ for cls in type(current_device).__mro__])
                print(f"[Hệ thống MRO]: {mro_chain}")

            elif choice == '3':
                print("--- GHI NHẬN SỐ LIỆU VẬN HÀNH ---")
                try:
                    hours_in = input("Nhập số giờ chạy mới phát sinh: ").strip()
                    if not hours_in.replace('.', '', 1).isdigit() or float(hours_in) <= 0:
                        raise ValueError("ERR-IOT-03")
                    hours = float(hours_in)
                    
                    current_device.add_operating_hours(hours)
                    
                    if isinstance(current_device, ProductionRobot):
                        prod_in = input("Nhập số lượng sản phẩm hoàn thành mới bổ sung: ").strip()
                        if not prod_in.isdigit() or int(prod_in) < 0:
                            raise ValueError("ERR-IOT-03")
                        current_device.completed_products += int(prod_in)
                        
                    if isinstance(current_device, ThermalSensor):
                        temp_in = input("Nhập chỉ số nhiệt độ đo được hiện tại: ").strip()
                        # Cho phép nhiệt độ âm/dương thực tế
                        try:
                            current_device.current_temperature = float(temp_in)
                        except ValueError:
                            raise ValueError("ERR-IOT-03")

                    print("[Thành công]: Đã cập nhật số liệu vận hành.")
                    print(f"Tổng số giờ chạy tích lũy: {current_device.operating_hours} giờ.")
                    
                    if isinstance(current_device, ProductionRobot):
                        print(f"Chỉ số hiệu suất thiết bị tổng thể (OEE): {current_device.track_performance():.1f}%")
                    elif isinstance(current_device, ThermalSensor):
                        print(f"Biên độ lệch nhiệt phát sinh: {current_device.track_performance():.1f} độ C")
                        
                except ValueError as e:
                    print_error("ERR-IOT-03")

            elif choice == '4':
                current_device.run_diagnostic()

            elif choice == '5':
                print("--- KIỂM KÊ & SO SÁNH TẢI (OPERATOR OVERLOADING) ---")
                if len(devices_list) < 2:
                    print("[Thông báo]: Cần có ít nhất 2 thiết bị trong hệ thống để so sánh. Hãy đăng ký thêm!")
                    continue
                
                print(f"Thiết bị hiện tại (A): {current_device.device_code} (Số giờ chạy: {current_device.operating_hours} giờ)")
                print("Danh sách các mã thiết bị đối ứng khả dụng:")
                for idx, dev in enumerate(devices_list):
                    if dev != current_device:
                        print(f"[{idx}] {dev.device_code} ({dev.device_name} - {dev.operating_hours} giờ)")
                
                try:
                    target_idx = int(input("Chọn số thứ tự thiết bị đối ứng (B) từ danh sách: ").strip())
                    if target_idx < 0 or target_idx >= len(devices_list) or devices_list[target_idx] == current_device:
                        raise IndexError
                    
                    device_b = devices_list[target_idx]
                    
                    # Thực hiện so sánh qua __lt__
                    if current_device < device_b:
                        cmp_res = "ÍT HƠN"
                    else:
                        cmp_res = "KHÔNG ÍT HƠN (Lớn hơn hoặc Bằng)"
                        
                    # Thực hiện cộng qua __add__
                    total_hours = current_device + device_b
                    
                    print(f"[Kết quả So sánh (__lt__)]: Hao mòn (số giờ chạy) của thiết bị A {cmp_res} thiết bị B.")
                    print(f"[Kết quả Tổng hợp (__add__)]: Tổng thời gian tải vận hành của cả 2 thiết bị là: {total_hours} giờ.")
                except (ValueError, IndexError):
                    print_error("ERR-IOT-06")
                except TypeError:
                    print_error("ERR-IOT-04")

            elif choice == '6':
                print("--- XUẤT DỮ LIỆU VẬN HÀNH RA CỔNG NGOẠI VI ---")
                print("1. Xuất dữ liệu qua cổng MQTT (Cloud Stream)")
                print("2. Đồng bộ số liệu vào hệ thống quản trị ERP")
                print("3. Kiểm thử cổng lỗi kiến trúc (Gây lỗi ngoại vi)")
                
                gate_choice = input("Chọn cổng kết nối ngoại vi (1-3): ").strip()
                if gate_choice == '1':
                    gateway = MQTTEngineGateway()
                elif gate_choice == '2':
                    gateway = ERPReportGateway()
                elif gate_choice == '3':
                    gateway = object() # Một class trống không có hàm process_stream để test lỗi
                else:
                    print_error("ERR-IOT-06")
                    continue
                
                try:
                    export_telemetry_data(gateway, current_device)
                except AttributeError:
                    print_error("ERR-IOT-05")

        elif choice == '7':
            print("Cảm ơn bạn đã sử dụng hệ thống Quản lý Thiết bị Rikkei Smart Factory IoT Pro!")
            break
        else:
            print_error("ERR-IOT-06")

if __name__ == "__main__":
    main()