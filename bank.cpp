#include <string>
#include <vector>
#include <deque>
#include <ctime>
#include <sstream>
#include <iomanip>
#include <pybind11/pybind11.h>
#include <pybind11/stl.h>

namespace py = pybind11;

struct Transaction {
    std::string type;
    double amount;
    std::string time;

    Transaction(std::string t, double a) : type(t), amount(a) {
        auto now = std::time(nullptr);
        std::stringstream ss;
        ss << std::put_time(std::localtime(&now), "%Y-%m-%d %H:%M:%S");
        time = ss.str();
    }
};

struct Account {
    int id;
    std::string owner;
    double balance;
    std::vector<Transaction> history;

    Account(int i, std::string n, double b) : id(i), owner(n), balance(b) {}

    void deposit(double amt) {
        balance += amt;
        history.emplace_back("Deposit", amt);
    }

    bool withdraw(double amt) {
        if (amt > balance) {
            history.emplace_back("Failed", amt);
            return false;
        }
        balance -= amt;
        history.emplace_back("Withdraw", amt);
        return true;
    }
};

struct Bank {
    std::vector<Account> accounts;
    std::deque<std::tuple<std::string, int, double>> queue;
    int next_id = 1000;

    std::string create_account(std::string name, double deposit) {
        accounts.emplace_back(next_id, name, deposit);
        next_id++;
        std::ostringstream msg;
        msg << "Account #" << accounts.back().id << " created for " << name
            << " with $" << std::fixed << std::setprecision(2) << deposit;
        return msg.str();
    }

    Account* find(int id) {
        for (auto& a : accounts) if (a.id == id) return &a;
        return nullptr;
    }

    void queue_task(std::string type, int id, double amt) {
        queue.emplace_back(type, id, amt);
    }

    std::vector<std::string> execute_all() {
        std::vector<std::string> log;
        while (!queue.empty()) {
            auto [type, id, amt] = queue.front();
            queue.pop_front();
            auto* acc = find(id);
            if (!acc) {
                log.push_back("Account not found: " + std::to_string(id));
                continue;
            }
            if (type == "Deposit") {
                acc->deposit(amt);
                log.push_back("Deposited $" + std::to_string(amt) + " to #" + std::to_string(id));
            } else if (type == "Withdraw") {
                if (!acc->withdraw(amt))
                    log.push_back("Failed to withdraw from #" + std::to_string(id));
                else
                    log.push_back("Withdrew $" + std::to_string(amt) + " from #" + std::to_string(id));
            }
        }
        return log;
    }
};

PYBIND11_MODULE(bankcore, m) {
    py::class_<Transaction>(m, "Transaction")
        .def_readonly("type", &Transaction::type)
        .def_readonly("amount", &Transaction::amount)
        .def_readonly("time", &Transaction::time);

    py::class_<Account>(m, "Account")
        .def_readonly("id", &Account::id)
        .def_readonly("owner", &Account::owner)
        .def_readonly("balance", &Account::balance)
        .def_readonly("history", &Account::history);

    py::class_<Bank>(m, "Bank")
        .def(py::init<>())
        .def("create_account", &Bank::create_account)
        .def("queue_task", &Bank::queue_task)
        .def("execute_all", &Bank::execute_all)
        .def("find", &Bank::find);
}
