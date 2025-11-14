
'use client'
import { FileText, Upload } from 'lucide-react'
import Image from 'next/image'
import Link from 'next/link'
import logo from '@/public/logo.jpeg'
import { usePathname } from 'next/navigation'

export default function Header() {
    const pathname = usePathname();
    const isActive = (href) => pathname === href;
    return (
        <header className="bg-linear-gradient-to-br object-fill from-slate-50 to-slate-100 shadow-md border-b border-slate-200">
            <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
                <div className="flex justify-between items-center h-16">
                    <div className="flex items-center space-x-3">
                        <Image src={logo} className="aspect-square rounded-full w-12" alt="Logo" />
                        <div>
                            <h1 className="text-xl font-bold text-gray-900">HumanSign</h1>
                            <p className="text-xs text-gray-500">Keystroke Notary</p>
                        </div>
                    </div>

                    <nav className="flex space-x-1 bg-slate-100 p-1 rounded-lg">
                        <Link
                            href="/"
                            className={`inline-flex items-center px-3 py-2 text-sm font-medium rounded-md ${isActive('/')
                                ? 'bg-blue-100 text-blue-700 border border-blue-300'
                                : 'text-gray-500 hover:text-gray-700'
                                }`} >
                            <FileText className="w-4 h-4 mr-2" />
                            Notary
                        </Link>
                        <Link
                            href="/decoder"
                            className={`inline-flex items-center px-3 py-2 text-sm font-medium rounded-md ${isActive('/decoder')
                                ? 'bg-blue-100 text-blue-700 border border-blue-300'
                                : 'text-gray-500 hover:text-gray-700'
                                }`} >
                            <Upload className="w-4 h-4 mr-2" />
                            Decoder
                        </Link>
                    </nav>
                </div>
            </div>
        </header >)
}