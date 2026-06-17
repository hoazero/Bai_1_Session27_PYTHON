"""
1. SƠ ĐỒ CẤU TRÚC KIẾN TRÚC (Architecture Class Hierarchy):
Hệ thống quản lý tài khoản Vietcombank Digibank được thiết kế dựa trên mô hình 
phân cấp hướng đối tượng kết hợp Mixin để tối ưu hóa khả năng tái sử dụng mã nguồn:

[BaseAccount] (Abstract Base Class)
   │   ├── Định nghĩa bộ khung thuộc tính chung: bank_name, _account_number, __balance.
   │   ├── Ép buộc các lớp con triển khai: deposit(), withdraw() qua @abstractmethod.
   │   └── Nạp chồng toán tử: __add__ (Cộng dồn số dư), __lt__ (So sánh số dư).
   │
   ├── [SavingsAccount] (Subclass 1)
   │      ├── Kế thừa BaseAccount, bổ sung thuộc tính: interest_rate.
   │      ├── Ghi đè withdraw(): Áp dụng phí phạt 2% khi rút trước hạn.
   │      └── Instance Method: apply_interest() để tích lũy lãi vào số dư.
   │
   ├── [CreditAccount] (Subclass 2)
   │      ├── Kế thừa BaseAccount, bổ sung thuộc tính: credit_limit.
   │      └── Ghi đè withdraw(): Cho phép số dư âm trong hạn mức thấu chi cho phép.
   │
   └── [HybridAccount] (Multiple Inheritance Subclass)
          ├── Đa kế thừa từ cả [SavingsAccount] và [DigitalPremiumMixin].
          └── Cơ chế MRO đảm bảo ưu tiên tính năng cốt lõi của tài khoản tiết kiệm,
              đồng thời tích hợp thêm tiện ích số cao cấp.

[DigitalPremiumMixin] (Mixin Class)
   └── Lớp tiện ích độc lập (Không kế thừa BaseAccount).
   └── Cung cấp hàm cashback_reward() để tính tiền hoàn 1% cho giao dịch lớn (> 5M).


2. BÁO CÁO KỸ THUẬT (Technical Report):
* Cơ chế MRO (Method Resolution Order) trong HybridAccount:
  Python sử dụng thuật toán C3 Linearization để thiết lập thứ tự tìm kiếm phương thức. 
  Khi gọi một hàm từ HybridAccount, Python sẽ quét theo thứ tự danh sách MRO:
  HybridAccount -> SavingsAccount -> BaseAccount -> DigitalPremiumMixin -> object.
  Điều này giải quyết triệt để bài toán "Kim cương" (Diamond Problem) trong đa kế thừa,
  giúp HybridAccount kế thừa chính xác constructor của SavingsAccount nhưng vẫn gọi 
  được hàm bổ trợ từ DigitalPremiumMixin thông qua super().

* Sức mạnh của Duck Typing trong Cổng thanh toán:
  Hàm toàn cục `process_payment(payment_gateway, account, amount)` không sử dụng bất kỳ
  câu lệnh kiểm tra kiểu dữ liệu nào (như isinstance). Nó chỉ quan tâm đối tượng truyền 
  vào `payment_gateway` có sở hữu phương thức `execute_pay` hay không. 
  Nhờ triết lý này, hệ thống Vietcombank Core có thể tích hợp thêm hàng trăm cổng thanh
  toán mới trong tương lai (Ví dụ: MomoGateway, ApplePayGateway...) mà hoàn toàn không 
  cần chỉnh sửa hay can thiệp vào mã nguồn của lớp tài khoản gốc.
"""

from abc import ABC, abstractmethod

# ==========================================
# 2. GATEWAY CLASSES (DUCK TYPING)
# ==========================================

class VNPayGateway:
    """Cổng thanh toán độc lập VNPay."""
    def execute_pay(self, account, amount: float):
        print(f"[Hệ thống VNPay]: Đang kết nối tới tài khoản {account.account_number}...")
        account.withdraw(amount)
        return True


class ViettelMoneyGateway:
    """Cổng thanh toán độc lập Viettel Money."""
    def execute_pay(self, account, amount: float):
        print(f"[Hệ thống Viettel Money]: Đang xác thực giao dịch cho tài khoản {account.account_number}...")
        account.withdraw(amount)
        return True


# ==========================================
# 3. MIXIN CLASS
# ==========================================

class DigitalPremiumMixin:
    """Lớp bổ trợ dịch vụ số cao cấp (Hoàn tiền cho khách hàng VIP)."""
    def cashback_reward(self, amount: float) -> float:
        if amount > 5000000:
            cashback = amount * 0.01  # Hoàn tiền 1%
            print(f"[Ưu đãi Premium]: Bạn được hoàn tiền 1% ({cashback:,.0f} VND) vào tài khoản!")
            return cashback
        return 0.0


# ==========================================
# 4. OOP CORE CLASSES
# ==========================================

class BaseAccount(ABC):
    """
    Lớp trừu tượng định nghĩa bộ khung chuẩn cho mọi tài khoản.
    @abstractmethod: Bắt buộc lớp con phải cụ thể hóa hành vi nạp/rút.
    """
    bank_name = "Vietcombank"

    def __init__(self, account_number: str, account_name: str):
        # Sử dụng static method kiểm tra tính hợp lệ trước khi gán dữ liệu
        if not self.validate_account_number(account_number):
            raise ValueError("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
            
        self._account_number = account_number
        self.account_name = account_name  # Kích hoạt setter chuẩn hóa tên bên dưới
        self.__balance = 0.0  # Đóng gói nghiêm ngặt thuộc tính private số dư

    @property
    def account_number(self) -> str:
        """@property: Cho phép truy cập đọc số tài khoản từ bên ngoài như một biến thường."""
        return self._account_number

    @property
    def account_name(self) -> str:
        """@property: Getter đọc tên tài khoản."""
        return self._account_name

    @account_name.setter
    def account_name(self, name: str):
        """@account_name.setter: Tự động chuẩn hóa tên (In hoa, loại bỏ khoảng trắng thừa)."""
        self._account_name = " ".join(name.strip().upper().split())

    @property
    def balance(self) -> float:
        """@property: Chỉ cung cấp quyền đọc số dư, ngăn chặn hành vi cố tình gán đè từ bên ngoài."""
        return self.__balance

    def _set_balance(self, amount: float):
        """Hàm nội bộ (Protected-like) hỗ trợ các lớp con ghi đè cập nhật lại số dư hợp lệ."""
        self.__balance = amount

    @abstractmethod
    def deposit(self, amount: float):
        """@abstractmethod: Phương thức trừu tượng nạp tiền, lớp con bắt buộc phải viết lại."""
        pass

    @abstractmethod
    def withdraw(self, amount: float):
        """@abstractmethod: Phương thức trừu tượng rút tiền, lớp con bắt buộc phải viết lại."""
        pass

    @staticmethod
    def validate_account_number(account_number: str) -> bool:
        """@staticmethod: Hàm tiện ích độc lập dùng để validate số tài khoản đầu vào."""
        return len(account_number) == 10 and account_number.isdigit()

    @classmethod
    def update_bank_name(cls, new_name: str):
        """@classmethod: Cho phép cập nhật tên ngân hàng áp dụng ngay cho toàn bộ các Class kế thừa."""
        cls.bank_name = new_name

    # --- OPERATOR OVERLOADING ---

    def __add__(self, other):
        """Nạp chồng toán tử + để gộp số dư của 2 tài khoản bất kỳ."""
        # Bẫy 3: Kiểm tra kiểu dữ liệu khi thực hiện nạp chồng toán tử
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance + other.balance

    def __lt__(self, other):
        """Nạp chồng toán tử < để so sánh số dư giữa 2 tài khoản."""
        # Bẫy 3: Kiểm tra kiểu dữ liệu khi thực hiện nạp chồng toán tử
        if not isinstance(other, BaseAccount):
            return NotImplemented
        return self.balance < other.balance


class SavingsAccount(BaseAccount):
    """Tài khoản Tiết kiệm phục vụ gửi tiền tích lũy định kỳ."""
    
    def __init__(self, account_number: str, account_name: str, interest_rate: float):
        # super(): Kế thừa constructor và các logic xử lý tên/số tài khoản từ lớp cha
        super().__init__(account_number, account_name)
        self.interest_rate = interest_rate

    def deposit(self, amount: float):
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0 VND.")
            return
        self._set_balance(self.balance + amount)

    def withdraw(self, amount: float):
        """Ghi đè phương thức rút tiền (Method Overriding): Phạt 2% phí rút trước hạn."""
        penalty_fee = amount * 0.02
        total_deduct = amount + penalty_fee
        
        if total_deduct > self.balance:
            print("Số dư tài khoản tiết kiệm không đủ để thực hiện giao dịch (bao gồm cả 2% phí phạt).")
            return
            
        self._set_balance(self.balance - total_deduct)
        print("Rút tiền thành công!")
        print(f"Số tiền rút: {amount:,.0f} VND")
        print(f"Phí phạt rút trước hạn (2%): {penalty_fee:,.0f} VND")
        print(f"Số dư còn lại: {self.balance:,.0f} VND")

    def apply_interest(self):
        """Tính toán tiền lãi và cộng dồn trực tiếp vào số dư tài khoản."""
        interest_earned = self.balance * self.interest_rate
        self._set_balance(self.balance + interest_earned)
        return interest_earned


class CreditAccount(BaseAccount):
    """Tài khoản Tín dụng tiêu trước trả sau."""
    
    def __init__(self, account_number: str, account_name: str, credit_limit: float = 20000000.0):
        super().__init__(account_number, account_name)
        self.credit_limit = credit_limit

    def deposit(self, amount: float):
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0 VND.")
            return
        self._set_balance(self.balance + amount)

    def withdraw(self, amount: float):
        """Ghi đè rút tiền: Bẫy 2 - Kiểm tra và chặn giao dịch vượt quá hạn mức tín dụng âm."""
        if self.balance - amount < -self.credit_limit:
            print("Giao dịch bị từ chối: Vượt quá hạn mức thấu chi cho phép!")
            return
            
        self._set_balance(self.balance - amount)
        print("Rút tiền thành công! (Sử dụng hạn mức thấu chi)")
        print(f"Số tiền rút: {amount:,.0f} VND")
        print(f"Số dư hiện tại: {self.balance:,.0f} VND")


class HybridAccount(SavingsAccount, DigitalPremiumMixin):
    """Tài khoản thế hệ mới tích hợp đa chức năng áp dụng Đa kế thừa."""
    
    def __init__(self, account_number: str, account_name: str, interest_rate: float):
        # Gọi chính xác phương thức khởi tạo của cha theo danh sách thứ tự MRO
        super().__init__(account_number, account_name, interest_rate)

    def deposit(self, amount: float):
        """Ghi đè nạp tiền kết hợp tính năng hoàn tiền tự động từ lớp bổ trợ Mixin."""
        if amount <= 0:
            print("Số tiền nạp phải lớn hơn 0 VND.")
            return
        
        # Gọi logic nạp tiền gốc của SavingsAccount
        super().deposit(amount)
        
        # Triển khai tính năng ưu đãi số cao cấp từ Mixin độc lập
        cashback = self.cashback_reward(amount)
        if cashback > 0:
            self._set_balance(self.balance + cashback)
            print(f"Số dư sau khi được ưu đãi hoàn tiền: {self.balance:,.0f} VND")


# ==========================================
# 5. GLOBAL DUCK TYPING FUNCTION
# ==========================================

def process_payment(payment_gateway, account, amount: float):
    """Hàm độc lập chứng minh sức mạnh của Duck Typing."""
    try:
        # Bẫy 4: Kiểm tra xem cổng thanh toán truyền vào có triển khai hàm execute_pay không
        success = payment_gateway.execute_pay(account, amount)
        if success:
            print("Xác thực thanh toán bằng Duck Typing thành công!")
            print(f"Tài khoản đã thanh toán hóa đơn giá trị: {amount:,.0f} VND.")
            print(f"Số dư mới: {account.balance:,.0f} VND.")
    except AttributeError:
        print("Lỗi hệ thống: Cổng thanh toán không hợp lệ hoặc chưa được tích hợp phương thức 'execute_pay'.")


# ==========================================
# 6. CLI MENU MANAGEMENT SYSTEM
# ==========================================

def main():
    accounts = []
    current_account = None

    # Khởi tạo sẵn một tài khoản đối ứng mặc định trong hệ thống để test Chức năng 5 (Overloading)
    mock_account = CreditAccount("0987654321", "TRAN THI BINH")
    mock_account.deposit(15000000)
    accounts.append(mock_account)

    while True:
        print("\n===== VIETCOMBANK DIGIBANK PRO SIMULATOR =====")
        print("1. Mở tài khoản mới (Chọn loại tài khoản)")
        print("2. Xem thông tin & Kiểm tra thứ tự kế thừa (MRO)")
        print("3. Giao dịch Nạp / Rút tiền & Tính điểm thưởng (Đa hình)")
        print("4. Tích lũy / Áp dụng lãi suất định kỳ")
        print("5. Kiểm tra tính năng gộp tài khoản & So sánh (Overloading)")
        print("6. Thanh toán hóa đơn qua Cổng trung gian (Duck Typing)")
        print("7. Thoát chương trình")
        print("==============================================")
        
        choice = input("Chọn chức năng (1-7): ").strip()

        if choice == "1":
            print("\n--- CHỌN LOẠI TÀI KHOẢN ---")
            print("1. Savings Account (Tài khoản Tiết kiệm)")
            print("2. Credit Account (Tài khoản Tín dụng)")
            print("3. Hybrid Account (Tài khoản Đa năng)")
            type_choice = input("Chọn loại tài khoản (1-3): ").strip()
            
            acc_num = input("Nhập số tài khoản 10 chữ số: ").strip()
            if not BaseAccount.validate_account_number(acc_num):
                print("Số tài khoản không hợp lệ! Phải gồm đúng 10 chữ số.")
                continue

            name = input("Nhập tên chủ tài khoản: ")

            try:
                if type_choice == "1":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.06): ").strip())
                    current_account = SavingsAccount(acc_num, name, rate)
                    print(f"\nMở tài khoản Tiết kiệm thành công!\nChủ tài khoản: {current_account.account_name}")
                elif type_choice == "2":
                    current_account = CreditAccount(acc_num, name)
                    print(f"\nMở tài khoản Tín dụng thành công!\nChủ tài khoản: {current_account.account_name}")
                elif type_choice == "3":
                    rate = float(input("Nhập lãi suất năm (ví dụ 0.06): ").strip())
                    current_account = HybridAccount(acc_num, name, rate)
                    print(f"\nMở tài khoản Đa năng Hybrid thành công!\nChủ tài khoản: {current_account.account_name}")
                else:
                    print("Lựa chọn loại tài khoản sai quy định.")
                    continue
                
                accounts.append(current_account)
            except Exception as e:
                print(f"Lỗi khởi tạo: {e}")

        elif choice == "2":
            if not current_account:
                print("Hệ thống chưa có thông tin tài khoản. Vui lòng mở tài khoản ở Chức năng 1 trước.")
                continue
            
            print("\n--- THÔNG TIN TÀI KHOẢN HIỆN TẠI ---")
            print(f"Loại tài khoản: {type(current_account).__name__}")
            print(f"Ngân hàng: {current_account.bank_name}")
            print(f"Số tài khoản: {current_account.account_number}")
            print(f"Chủ tài khoản: {current_account.account_name}")
            print(f"Số dư: {current_account.balance:,.0f} VND")
            
            if hasattr(current_account, 'interest_rate'):
                print(f"Lãi suất: {current_account.interest_rate * 100}% / năm")
            if isinstance(current_account, CreditAccount):
                print(f"Hạn mức tín dụng: {current_account.credit_limit:,.0f} VND")
                
            print(f"\n[MRO Kỹ thuật]: {[cls.__name__ for cls in type(current_account).__mro__]}")

        elif choice == "3":
            if not current_account:
                print("Vui lòng active tài khoản tại chức năng 1 trước.")
                continue
            print("\n--- GIAO DỊCH NẠP / RÚT TIỀN ---")
            print("1. Nạp tiền")
            print("2. Rút tiền")
            tx_type = input("Chọn giao dịch (1-2): ").strip()
            amount = float(input("Nhập số tiền: ").strip())

            if tx_type == "1":
                # Tính đa hình tự động gọi hàm nạp tiền tương ứng của Object
                current_account.deposit(amount)
                if not isinstance(current_account, HybridAccount):
                    print(f"Nạp tiền thành công! Số dư hiện tại: {current_account.balance:,.0f} VND")
            elif tx_type == "2":
                # Tính đa hình tự động rẽ nhánh xử lý logic phạt rút hoặc thấu chi âm của từng tài khoản
                current_account.withdraw(amount)

        elif choice == "4":
            if not current_account:
                print("Vui lòng mở tài khoản tại chức năng 1 trước.")
                continue
            
            if hasattr(current_account, 'apply_interest'):
                print("\n--- TÍNH LÃI ĐỊNH KỲ ---")
                old_balance = current_account.balance
                interest = current_account.apply_interest()
                print(f"Số dư trước tính lãi: {old_balance:,.0f} VND")
                print(f"Lãi suất năm: {current_account.interest_rate * 100}%")
                print(f"Tiền lãi nhận được: +{interest:,.0f} VND")
                print(f"Số dư mới sau khi cộng lãi: {current_account.balance:,.0f} VND")
            else:
                print("Tài khoản hiện tại không hỗ trợ tính năng tích lũy tính lãi định kỳ.")

        elif choice == "5":
            if not current_account:
                print("Vui lòng mở tài khoản tại chức năng 1 trước.")
                continue
            print("\n--- ĐỒNG BỘ & SO SÁNH TÀI KHOẢN (OPERATOR OVERLOADING) ---")
            print(f"Tài khoản hiện tại (A): {current_account.account_name} (Số dư: {current_account.balance:,.0f} VND)")
            print(f"Tài khoản đối ứng (B) trên hệ thống: {mock_account.account_number} ({mock_account.account_name} - Số dư: {mock_account.balance:,.0f} VND)")
            
            # Kiểm thử Operator So Sánh __lt__
            if current_account < mock_account:
                print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A NHỎ HƠN số dư tài khoản B.")
            else:
                print("[Kết quả So sánh (__lt__)]: Số dư tài khoản A LỚN HƠN HOẶC BẰNG số dư tài khoản B.")
                
            # Kiểm thử Operator Cộng __add__
            total_fund = current_account + mock_account
            print(f"[Kết quả Tổng hợp (__add__)]: Tổng số tiền sở hữu của cả 2 tài khoản là: {total_fund:,.0f} VND.")

        elif choice == "6":
            if not current_account:
                print("Vui lòng mở tài khoản trước khi thực hiện thanh toán.")
                continue
            print("\n--- THANH TOÁN HÓA ĐƠN QUA CỔNG TRUNG GIAN ---")
            print("1. Thanh toán qua VNPay")
            print("2. Thanh toán qua Viettel Money")
            gateway_choice = input("Chọn cổng thanh toán (1-2): ").strip()
            bill_amount = float(input("Nhập số tiền hóa đơn: ").strip())

            if gateway_choice == "1":
                gateway = VNPayGateway()
            elif gateway_choice == "2":
                gateway = ViettelMoneyGateway()
            else:
                gateway = object()  # Truyền một object rác không chứa hàm thích hợp nhằm kích hoạt kiểm thử Bẫy dữ liệu số 4

            process_payment(gateway, current_account, bill_amount)

        elif choice == "7":
            print("Cảm ơn đã trải nghiệm hệ thống Vietcombank Digibank Pro Simulator!")
            break
        else:
            print("Lựa chọn từ 1-7 không hợp lệ. Vui lòng thử lại!")

if __name__ == "__main__":
    # Bẫy 1: Ngăn chặn triệt để hành vi khởi tạo lớp trừu tượng BaseAccount trực tiếp từ lập trình viên
    try:
        abstract_test = BaseAccount("1234567890", "TEST ABSTRACT")
    except TypeError:
        print("[Hệ thống Bảo mật]: Chặn đứng hành vi khởi tạo trực tiếp lớp trừu tượng BaseAccount thành công.")
        
    main()