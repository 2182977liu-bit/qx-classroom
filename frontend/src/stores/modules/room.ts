import { defineStore } from 'pinia'
import { ref } from 'vue'
import {
  createRoom as createRoomApi,
  getRooms as getRoomsApi,
  getRoomDetail as getRoomDetailApi,
  closeRoom as closeRoomApi,
  joinRoom as joinRoomApi,
  type CreateRoomParams,
  type RoomInfo,
} from '@/api/modules/room'

export const useRoomStore = defineStore('room', () => {
  // ==================== State ====================
  const currentRoom = ref<RoomInfo | null>(null)
  const rooms = ref<RoomInfo[]>([])
  const total = ref(0)
  const onlineCount = ref(0)

  // ==================== Actions ====================

  /** 创建房间 */
  async function createRoom(data: CreateRoomParams) {
    const res = await createRoomApi(data)
    currentRoom.value = res
    rooms.value.unshift(res)
    return res
  }

  /** 获取房间列表 */
  async function fetchRooms(page = 1, pageSize = 20) {
    const res = await getRoomsApi(page, pageSize)
    rooms.value = res.items
    total.value = res.total
  }

  /** 加入房间 */
  async function joinRoom(roomCode: string) {
    const res = await joinRoomApi(roomCode)
    currentRoom.value = res
    return res
  }

  /** 关闭房间 */
  async function closeRoom(id: number) {
    await closeRoomApi(id)
    if (currentRoom.value?.id === id) {
      currentRoom.value = { ...currentRoom.value, status: 'closed' }
    }
    const idx = rooms.value.findIndex((r) => r.id === id)
    if (idx !== -1) {
      rooms.value[idx] = { ...rooms.value[idx], status: 'closed' }
    }
  }

  /** 设置当前房间 */
  async function setCurrentRoom(id: number) {
    const res = await getRoomDetailApi(id)
    currentRoom.value = res
    onlineCount.value = res.online_count
  }

  /** 更新在线人数 */
  function setOnlineCount(count: number) {
    onlineCount.value = count
  }

  return {
    currentRoom,
    rooms,
    total,
    onlineCount,
    createRoom,
    fetchRooms,
    joinRoom,
    closeRoom,
    setCurrentRoom,
    setOnlineCount,
  }
})
