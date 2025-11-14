export default function footer() {
    return (<footer className="bg-white border-t border-slate-200 mt-12">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
            <div className="flex flex-col md:flex-row justify-between items-center">
                <p className="text-sm text-gray-600">
                    HumanSign - Cryptographic Proof of Human Authorship • v1.0.0
                </p>
                <div className="flex items-center space-x-2 mt-2 md:mt-0">
                    <span className="text-xs text-gray-500">Secure • Verifiable • Tamper-Proof</span>
                </div>
            </div>
        </div>
    </footer>
    )
}